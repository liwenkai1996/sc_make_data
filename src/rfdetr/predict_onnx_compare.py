#!/usr/bin/env python3
"""
使用ONNX Runtime进行DETR推理
作为TensorRT的备选方案
"""

import onnxruntime as ort
import numpy as np
import cv2
import os
import time

class ONNXDETRPredictor:
    def __init__(self, onnx_path):
        """初始化ONNX推理器"""
        self.onnx_path = onnx_path
        
        # 创建推理会话
        providers = ['CUDAExecutionProvider', 'CPUExecutionProvider']
        self.session = ort.InferenceSession(onnx_path, providers=providers)
        
        # 获取输入输出信息
        self.input_name = self.session.get_inputs()[0].name
        self.output_names = [output.name for output in self.session.get_outputs()]
        
        print(f"✓ ONNX模型加载成功: {onnx_path}")
        print(f"  输入: {self.input_name}")
        print(f"  输出: {self.output_names}")
        
        # 获取输入形状
        input_shape = self.session.get_inputs()[0].shape
        print(f"  输入形状: {input_shape}")
        
        # 检查是否使用GPU
        if 'CUDAExecutionProvider' in self.session.get_providers():
            print("✓ 使用GPU推理 (CUDA)")
        else:
            print("⚠️ 使用CPU推理")
    
    def preprocess(self, image, target_size=(1680, 1680)):
        """预处理图像"""
        print(f"预处理图像到尺寸: {target_size}")
        
        # 调整图像大小
        input_data = cv2.resize(image, target_size)
        
        # BGR转RGB
        input_data = cv2.cvtColor(input_data, cv2.COLOR_BGR2RGB)
        
        # 转换通道顺序 HWC to CHW
        input_data = input_data.transpose(2, 0, 1)
        
        # 添加批次维度
        input_data = np.expand_dims(input_data, axis=0)
        
        # 归一化到 [0, 1]
        input_data = input_data / 255.0
        
        # 使用ImageNet均值和方差进行正则化
        means = np.array([0.485, 0.456, 0.406]).reshape(1, 3, 1, 1)
        stds = np.array([0.229, 0.224, 0.225]).reshape(1, 3, 1, 1)
        input_data = (input_data - means) / stds
        
        # 确保内存连续
        input_data = np.ascontiguousarray(input_data)
        
        # 转换为float32
        input_data = input_data.astype(np.float32)
        
        print(f"输入数据形状: {input_data.shape}, 数据类型: {input_data.dtype}")
        return input_data
    
    def predict(self, image):
        """执行推理"""
        # 预处理
        input_data = self.preprocess(image)
        
        # 执行推理
        start_time = time.time()
        outputs = self.session.run(self.output_names, {self.input_name: input_data})
        inference_time = time.time() - start_time
        
        print(f"推理完成，耗时: {inference_time:.4f}秒")
        
        # 打印输出信息
        for i, output in enumerate(outputs):
            print(f"输出 {i}: 形状 {output.shape}, 数据类型 {output.dtype}")
        
        return outputs
    
    def postprocess(self, outputs):
        """后处理推理结果"""
        if len(outputs) >= 2:
            dets = outputs[0]  # 检测框
            labels = outputs[1]  # 类别概率
            
            print(f"\n=== 后处理结果 ===")
            print(f"检测框数量: {dets.shape[1]}")
            print(f"类别数量: {labels.shape[2]}")
            
            # 这里可以添加具体的后处理逻辑
            # 比如NMS、置信度过滤等
            
            return {
                'detections': dets,
                'labels': labels,
                'num_detections': dets.shape[1]
            }
        else:
            print("输出格式不符合预期")
            return None

def main():
    """主函数"""
    print("=== ONNX Runtime DETR推理测试 ===")
    
    # 文件路径
    onnx_path = "/home/work/liwenkai/sc_make_data/output/inference_model.onnx"
    test_image_path = "/home/work/liwenkai/sc_make_data/src/rfdetr/testImgs/testvit/0dd6ecc8cb18ea0ddb95ac2036ffd338.jpeg"
    
    # 检查文件是否存在
    if not os.path.exists(onnx_path):
        print(f"❌ ONNX文件不存在: {onnx_path}")
        return
    
    if not os.path.exists(test_image_path):
        print(f"❌ 测试图像不存在: {test_image_path}")
        return
    
    try:
        # 创建推理器
        print(f"创建ONNX推理器...")
        predictor = ONNXDETRPredictor(onnx_path)
        
        # 读取测试图像
        print(f"读取测试图像: {test_image_path}")
        image = cv2.imread(test_image_path)
        
        if image is None:
            print("❌ 无法读取图像")
            return
        
        print(f"图像尺寸: {image.shape}")
        
        # 执行推理
        print("\n开始推理...")
        outputs = predictor.predict(image)
        
        # 后处理
        results = predictor.postprocess(outputs)
        
        if results:
            print("✅ 推理成功!")
            print(f"检测到 {results['num_detections']} 个目标")
        else:
            print("⚠️ 推理完成但后处理失败")
        
    except Exception as e:
        print(f"❌ 推理失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()