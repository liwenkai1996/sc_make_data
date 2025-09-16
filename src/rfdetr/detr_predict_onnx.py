import numpy as np
import onnxruntime as ort
import cv2

# 加载 ONNX 模型
session = ort.InferenceSession(r'/home/work/liwenkai/sc_make_data/output/inference_model.sim.onnx')

# 获取输入和输出名称
input_name = session.get_inputs()[0].name
output_names = [output.name for output in session.get_outputs()]

# 读取图像并进行预处理
input_data = cv2.imread(r'/home/work/liwenkai/sc_make_data/src/rfdetr/testImgs/testvit/0dd6ecc8cb18ea0ddb95ac2036ffd338.jpeg')

# 1. 调整图像尺寸到模型期望的输入尺寸
target_size = (1680, 1680)
input_data = cv2.resize(input_data, target_size)

# 2. BGR转RGB
input_data = cv2.cvtColor(input_data, cv2.COLOR_BGR2RGB)

# 3. 转换通道顺序 HWC to CHW
input_data = input_data.transpose(2, 0, 1)

# 4. 添加批次维度
input_data = np.expand_dims(input_data, axis=0)

# 5. 归一化到 [0, 1]
input_data = input_data / 255.0

# 6. 使用ImageNet均值和方差进行正则化
means = np.array([0.485, 0.456, 0.406]).reshape(1, 3, 1, 1)
stds = np.array([0.229, 0.224, 0.225]).reshape(1, 3, 1, 1)
input_data = (input_data - means) / stds

# 7. 确保内存连续并转换为float32
input_data = np.ascontiguousarray(input_data)
input_data = input_data.astype(np.float32)


# 执行推理
outputs = session.run(output_names, {input_name: input_data})

# 解析输出
dets = outputs[0]  # 形状为 [1, 300, 4]
labels = outputs[1]  # 形状为 [1, 300, 43]

# 打印输出结果
print("dets shape:", dets.shape)
print("labels shape:", labels.shape)
print("labels min:", labels.min())
print("labels max:", labels.max())

# 如果需要进一步处理输出，可以根据具体任务进行解析
# 例如，dets 包含检测框信息，labels 包含类别信息