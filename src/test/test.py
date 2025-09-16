# # # # import cv2
# # # # from ultralytics import YOLO

# # # # # 加载模型
# # # # model = YOLO(r'/home/work/liwenkai/sc_make_data/src/train/soda_train_test/train_yolov8m-rfb-multiseam/train/weights/best.onnx')

# # # # # 读取图片
# # # # img_path = "/home/work/liwenkai/smart_construction/testImg/testImgs30/hptm1450.jpg"
# # # # image = cv2.imread(img_path)

# # # # # 进行预测
# # # # results = model.predict(source=img_path, conf=0.25,imgsz=(1920,1920))

# # # # # 遍历预测结果
# # # # for r in results:
# # # #     boxes = r.boxes  # 获取边界框信息
# # # #     for box in boxes:
# # # #         # 获取边界框坐标
# # # #         xyxy = box.xyxy[0].cpu().numpy().astype(int)
# # # #         # 获取类别索引
# # # #         cls = int(box.cls[0].cpu().numpy())
# # # #         # 获取类别名称（假设模型有类别名称列表）
# # # #         class_name = model.names[cls] if hasattr(model, 'names') else str(cls)
# # # #         # 获取置信度
# # # #         conf = float(box.conf[0].cpu().numpy())
        

# # # #         # 绘制边界框
# # # #         cv2.rectangle(image, (xyxy[0], xyxy[1]), (xyxy[2], xyxy[3]), (0, 255, 0), 2)

# # # #         # 绘制类别标签和置信度
# # # #         label = f"{class_name}: {conf:.2f}"
# # # #         print(label,conf)
# # # #         cv2.putText(image, label, (xyxy[0], xyxy[1] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

# # # # # 保存绘制后的图片
# # # # output_path = "/home/work/liwenkai/sc_make_data/doc/hd21_detected.jpg"
# # # # cv2.imwrite(output_path, image)

# # # # # 显示绘制后的图片（可选）
# # # # # cv2.imshow('Detected Image', image)
# # # # # cv2.waitKey(0)
# # # # # cv2.destroyAllWindows()



# # # import onnxruntime as ort
# # # import numpy as np

# # # # 加载 ONNX 模型
# # # model_path = '/home/model/mot/osnet_x0_75_imagenet.onnx'
# # # session = ort.InferenceSession(model_path)

# # # # 获取模型的输入名称和形状
# # # input_name = session.get_inputs()[0].name
# # # input_shape = session.get_inputs()[0].shape

# # # # 处理动态形状，将字符串占位符替换为合适的整数值
# # # processed_shape = []
# # # for dim in input_shape:
# # #     if isinstance(dim, str):
# # #         # 这里假设动态维度的大小为 1，你可以根据实际情况修改
# # #         processed_shape.append(1)
# # #     else:
# # #         processed_shape.append(dim)
# # # input_shape = tuple(processed_shape)
# # # # 准备输入数据
# # # # 这里假设输入数据是一个随机的张量，你需要根据实际情况替换为合适的数据
# # # input_data = np.random.randn(*input_shape).astype(np.float32)
# # # import time
# # # t1 = time.time()
# # # for _ in range(100):   
# # #     # 运行推理
# # #     outputs = session.run(None, {input_name: input_data})
# # # t2 = time.time()
# # # print(rf'cost {t2-t1}')
# # # # 输出结果
# # # print("推理结果:")
# # # for output in outputs:
# # #     print(output.shape)
# # #     print(output)
    
    
# # import os
# # label_path = '/home/data/mmyolo_train/dataset_new/output/sc_datasets/val/labels/2ed29f24f4c4941df967fd187c5247ce.txt'
# # # 检查文件是否为空
# # if os.path.getsize(label_path) == 0:
# #     print(f"文件 {label_path} 为空。")
# # else:
# #     print(f"文件 {label_path} 不为空。")

# # import math
# # x = 3992.1653283713863- 3023.642908251117
# # y = 737.0168154953927 - 971.8554907117979
# # theta = math.atan2(y, x)
# # print(theta)


# from PIL import Image

# def remove_background(image_path, output_path):
#     img = Image.open(image_path).convert('RGBA')
#     data = img.getdata()
#     new_data = []
#     for item in data:
#         # 检查颜色是否接近黑色，可根据实际情况调整阈值
#         if item[0] < 50 and item[1] < 50 and item[2] < 50:
#             new_data.append((255, 255, 255, 0))  # 变为透明
#         else:
#             new_data.append(item)  # 保持原样
#     img.putdata(new_data)
#     img.save(output_path)

# # 替换为实际的图片路径和输出路径
# remove_background('/home/work/liwenkai/sc_make_data/224.png', '/home/work/liwenkai/sc_make_data/output_image.png')


import math

def sort_points_clockwise(points):
    """
    按照顺时针方向排列四个点，从相对左上的点开始
    
    参数:
        points: 包含四个点坐标的列表，每个点是[x, y]形式
    
    返回:
        按顺时针排列的点列表
    """
    # 计算中心点
    center_x = sum(p[0] for p in points) / 4
    center_y = sum(p[1] for p in points) / 4
    
    # 计算每个点相对于中心点的角度
    def angle(point):
        x, y = point
        dx = x - center_x
        dy = y - center_y
        # 在图像坐标系中，y轴向下为正，所以角度计算需要调整
        # 我们希望顺时针方向角度增加
        return math.atan2(-dx, dy)  # 注意这里是-dx而不是dx
    
    # 按照角度排序（顺时针方向）
    sorted_points = sorted(points, key=angle)
    
    # 找到相对左上的点（x+y最小的点）
    top_left = min(points, key=lambda p: p[0] + p[1])
    
    # 找到排序后列表中相对左上点的位置
    start_idx = sorted_points.index(top_left)
    
    # 重新排列，从相对左上点开始
    ordered = []
    for i in range(4):
        ordered.append(sorted_points[(start_idx + i) % 4])
    
    return ordered

# 使用示例
coordinates = [
    [2151.61083984375, 1945.92236328125], 
    [2216.61083984375, 1945.827392578125], 
    [2216.38916015625, 1794.07763671875], 
    [2151.38916015625, 1794.172607421875]
]

sorted_points = sort_points_clockwise(coordinates)

# 通常排序后的顺序是：左上、右上、右下、左下
top_left, top_right, bottom_right, bottom_left = sorted_points

print(f"左上: {top_left}")
print(f"右上: {top_right}")
print(f"右下: {bottom_right}")
print(f"左下: {bottom_left}")