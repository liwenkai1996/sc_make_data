import os
import cv2
import supervision as sv
from rfdetr import RFDETRBase
# 本地图片路径（请替换为你的图片地址）
image_path = "/home/work/liwenkai/sc_make_data/src/rtdetr/Snipaste_2025-08-01_17-08-59.jpg" 
# 标注结果保存路径
output_path = "/home/work/liwenkai/sc_make_data/src/rtdetr/annotated_result.jpg"

# 读取图片（OpenCV默认读取为BGR格式）
image = cv2.imread(image_path)
if image is None:
    raise FileNotFoundError(f"无法读取图片，请检查路径是否正确：{image_path}")

# 转换为RGB格式（模型通常需要RGB输入）
image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

# 加载RF-DETR模型
model = RFDETRBase(pretrain_weights='/home/model/od/rf-detr/xn/checkpoint.pth').get_model("rfdetr-base")

# 模型推理（置信度阈值0.5）
predictions = model.infer(image_rgb, confidence=0.5)[0]

# 转换为supervision的Detections格式
detections = sv.Detections.from_inference(predictions)

# 准备标签（类别名称）
labels = [prediction.class_name for prediction in predictions.predictions]

# 标注图片
# 注意：supervision的annotate方法需要RGB格式图片
annotated_image_rgb = image_rgb.copy()
annotated_image_rgb = sv.BoxAnnotator(color=sv.ColorPalette.ROBOFLOW).annotate(
    annotated_image_rgb, detections
)
annotated_image_rgb = sv.LabelAnnotator(color=sv.ColorPalette.ROBOFLOW).annotate(
    annotated_image_rgb, detections, labels
)

# 将RGB转换回BGR格式（OpenCV保存需要BGR）
annotated_image_bgr = cv2.cvtColor(annotated_image_rgb, cv2.COLOR_RGB2BGR)

# 保存标注结果
cv2.imwrite(output_path, annotated_image_bgr)
print(f"标注结果已保存至：{os.path.abspath(output_path)}")

# from rfdetr import RFDETRBase

# # 注意使用关键字参数，而非位置参数
# model = RFDETRBase(pretrain_weights='/home/model/od/rf-detr/xn/checkpoint.pth')

# # 导出时指定输入尺寸（如 (640, 640)，注意顺序是否为 (height, width)）
# model.export(
#     output_file="rfdetr_1920.onnx"  # 可选：指定输出文件名
# )