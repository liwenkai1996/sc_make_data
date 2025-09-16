import tensorrt as trt
import pycuda.driver as cuda
import pycuda.autoinit
import numpy as np
import cv2
import os

class TrtDETRPredictor:
    def __init__(self, engine_path):
        self.engine_path = engine_path
        self.logger = trt.Logger(trt.Logger.WARNING)
        self.runtime = trt.Runtime(self.logger)
        
        # 加载engine文件
        with open(engine_path, "rb") as f:
            self.engine = self.runtime.deserialize_cuda_engine(f.read())
        
        self.context = self.engine.create_execution_context()
        
        # 获取输入输出信息
        self.inputs = []
        self.outputs = []
        self.bindings = []
        
        # 初始化输出相关列表
        self.output_names = []
        self.output_shapes = []
        self.output_dtypes = []
        
        # 兼容TensorRT 10.x版本
        try:
            # 新版本API
            num_bindings = self.engine.num_io_tensors
            print(f"✓ 使用TensorRT 10.x API，绑定数量: {num_bindings}")
        except AttributeError:
            # 兼容旧版本API
            num_bindings = self.engine.num_bindings
            print(f"✓ 使用TensorRT 8.x API，绑定数量: {num_bindings}")
        
        for i in range(num_bindings):
            try:
                # 新版本API
                binding_name = self.engine.get_tensor_name(i)
                binding_shape = self.engine.get_tensor_shape(binding_name)
                binding_dtype = trt.nptype(self.engine.get_tensor_dtype(binding_name))
                is_input = self.engine.get_tensor_mode(binding_name) == trt.TensorIOMode.INPUT
            except AttributeError:
                # 兼容旧版本API
                binding_name = self.engine.get_binding_name(i)
                binding_shape = self.engine.get_binding_shape(i)
                binding_dtype = trt.nptype(self.engine.get_binding_dtype(i))
                is_input = self.engine.binding_is_input(i)
            
            print(f"绑定 {i}: {binding_name}, 形状: {binding_shape}, 类型: {binding_dtype}, 输入: {is_input}")
            
            # 计算内存大小 - 兼容动态形状
            if -1 in binding_shape:  # 动态形状
                # 使用默认形状或设置具体值
                if binding_shape[0] == -1:  # batch维度
                    binding_shape = (1,) + tuple(binding_shape[1:])
                if binding_shape[2] == -1 or binding_shape[3] == -1:  # 高度或宽度维度
                    binding_shape = (binding_shape[0], binding_shape[1], 640, 640)  # 默认尺寸
                print(f"  动态形状调整为: {binding_shape}")
            
            # 分配GPU内存
            size = trt.volume(binding_shape)
            host_mem = cuda.pagelocked_empty(size, binding_dtype)
            device_mem = cuda.mem_alloc(host_mem.nbytes)
            self.bindings.append(int(device_mem))
            
            if is_input:  # 输入
                self.input_name = binding_name
                self.input_shape = binding_shape
                self.input_dtype = binding_dtype
                self.inputs.append({'host': host_mem, 'device': device_mem})
                print(f"  输入张量: {binding_name}, 形状: {binding_shape}")
            else:  # 输出
                self.output_names.append(binding_name)
                self.output_shapes.append(binding_shape)
                self.output_dtypes.append(binding_dtype)
                self.outputs.append({'host': host_mem, 'device': device_mem})
                print(f"  输出张量: {binding_name}, 形状: {binding_shape}")

    def preprocess(self, image):
        # 获取输入形状
        input_shape = self.input_shape
        target_size = (input_shape[2], input_shape[3])  # (height, width)
        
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

    def infer(self, input_data):
        # 将输入数据复制到GPU
        cuda.memcpy_htod(self.inputs[0]['device'], input_data)
        
        # 执行推理 - 兼容TensorRT 10.x
        try:
            # 新版本API
            self.context.execute_v2(bindings=self.bindings)
            print("✓ 使用execute_v2执行推理")
        except Exception as e:
            print(f"execute_v2失败，尝试execute: {e}")
            try:
                # 兼容旧版本API
                self.context.execute(bindings=self.bindings)
                print("✓ 使用execute执行推理")
            except Exception as e2:
                print(f"execute也失败: {e2}")
                raise e2
        
        # 从GPU获取输出
        output_data = []
        for i, output in enumerate(self.outputs):
            cuda.memcpy_dtoh(output['host'], output['device'])
            # 重塑输出数据到正确的形状
            output_shape = self.output_shapes[i]
            output_data.append(output['host'].copy().reshape(output_shape))
            print(f"输出 {i}: 形状 {output_shape}, 数据类型 {output['host'].dtype}")
        
        return output_data

    def predict(self, image):
        # 预处理
        input_data = self.preprocess(image)
        
        # 推理
        outputs = self.infer(input_data)
        
        # 后处理
        # 根据你的模型输出格式进行后处理
        return outputs

    def __del__(self):
        # 清理资源
        try:
            if hasattr(self, 'context'):
                self.context = None
            if hasattr(self, 'engine'):
                self.engine = None
            if hasattr(self, 'runtime'):
                self.runtime = None
        except:
            pass

# 使用示例
if __name__ == "__main__":
    try:
        print("=== TensorRT DETR推理测试 ===")
        
        # 检查引擎文件是否存在
        engine_path = "/home/work/liwenkai/sc_make_data/output/inference_model_32.engine"
        if not os.path.exists(engine_path):
            print(f"❌ 引擎文件不存在: {engine_path}")
            exit(1)
        
        # 创建推理器
        print(f"加载引擎文件: {engine_path}")
        predictor = TrtDETRPredictor(engine_path)
        
        # 测试图像路径
        test_image_path = "/home/work/liwenkai/sc_make_data/src/rfdetr/testImgs/testvit/0dd6ecc8cb18ea0ddb95ac2036ffd338.jpeg"
        
        if not os.path.exists(test_image_path):
            print(f"❌ 测试图像不存在: {test_image_path}")
            exit(1)
        
        # 读取图像
        print(f"读取测试图像: {test_image_path}")
        image = cv2.imread(test_image_path)
        
        if image is None:
            print("❌ 无法读取图像")
            exit(1)
        
        print(f"图像尺寸: {image.shape}")
        
        # 执行推理
        print("开始推理...")
        results = predictor.predict(image)
        
        print("✅ 推理成功!")
        print(f"输出数量: {len(results)}")
        for i, result in enumerate(results):
            print(f"输出 {i}: 形状 {result.shape}, 数据类型 {result.dtype}")
        
    except Exception as e:
        print(f"❌ 推理失败: {e}")
        import traceback
        traceback.print_exc()