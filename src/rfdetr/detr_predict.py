import io
import requests
import supervision as sv
from PIL import Image
from rfdetr import RFDETRBase
from rfdetr.util.coco_classes import COCO_CLASSES
import os

import cv2
import numpy as np

# from tools import visualize_detections

# proxy_url = 'http://127.0.0.1:7890'
# os.environ['HTTP_PROXY'] = proxy_url
# os.environ['HTTPS_PROXY'] = proxy_url
# os.environ['http_proxy'] = proxy_url
# os.environ['https_proxy'] = proxy_url
def resize_and_pad(image_path, target_size=1680, pad_color=(128, 128, 128)):
    """
    将图像长边缩放到target_size，短边按比例缩放后仅在右侧或下方用pad_color填充
    
    参数:
        image_path: 图像路径
        target_size: 目标长边尺寸
        pad_color: 填充颜色，默认为灰色(128,128,128)
    
    返回:
        处理后的图像
    """
    # 打开图像
    image = Image.open(image_path)
    width, height = image.size
    
    # 计算缩放比例（长边缩放到target_size）
    if width >= height:
        # 宽度是长边，缩放到target_size
        scale = target_size / width
    else:
        # 高度是长边，缩放到target_size
        scale = target_size / height
    
    # 计算缩放后的尺寸
    new_width = int(round(width * scale))
    new_height = int(round(height * scale))
    
    # 缩放图像（使用高质量算法）
    resized_image = image.resize((new_width, new_height), Image.LANCZOS)
    
    # 计算需要填充的像素数
    pad_width = target_size - new_width  # 仅在右侧填充
    pad_height = target_size - new_height  # 仅在下方填充
    
    # 转换为numpy数组进行填充
    img_array = np.array(resized_image)  # 形状为 (H, W, 3)
    
    # 定义填充边界（左,右,上,下）- 只填充右侧和下方
    padding = (0, pad_width, 0, pad_height)  # (左, 右, 上, 下)
    
    # 准备填充值，适配3通道图像
    pad_values = np.array(pad_color)[:, np.newaxis]  # 转换为 (3,1) 形状
    
    # 填充边界（仅右侧和下方）
    padded_array = np.pad(
        img_array,
        ((padding[2], padding[3]),  # 高度方向填充（上, 下）
         (padding[0], padding[1]),  # 宽度方向填充（左, 右）
         (0, 0)),                   # 通道方向不填充
        mode='constant',
        constant_values=pad_values
    )
    
    # 转换回PIL图像
    return Image.fromarray(padded_array)

CLASSES = [
    'gap',
    'ground',
    'head',
    'helmet',
    'offground',
    'safebelt',
    'vest',
    'puddle',
    'crane',
    'tower_crane',
    'hook',
    'machine',
    'ship',
    'slogan',
    'fire',
    'smoke',
    'buoy',
    'hole_safety',
    'hole_unsafety',
    'rebar',
    'scar',
    'wire',
    'nowire',
    'car',
    'truck',
    'bus',
    'cow',
    'sheep',
    'cone',
    'gantry',
    'other',
    'straight_sign',
    'left_sign', 
    'right_sign',
    'straight_left_sign',
    'straight_right_sign',
    'turn_sign',
    'straight_turn_sign',
    'traffic_light',
    'bike',
    'electric_bike',
    'crosswalk',
    'camera',
    "boom",
    "oxygen_cylinder",
    "enclosure",
    "slope",
    "mixing_plant",
    "foundation_pit",
    ]


SC_CLASSES = {i: cls for i, cls in enumerate(CLASSES)}

model = RFDETRBase(
    # resolution=1960,
    pretrain_weights=r'/home/model/od/rf-detr/v1/checkpoint_best_ema.pth',
    # use_obb=True
)
# model.
# model = model.optimize_for_inference()

# img_pack = 'testimgs23'

# root_path = fr'/home/work/liwenkai/sc_make_data/src/rfdetr/testImgs/{img_pack}'
# out_path = fr'/home/work/liwenkai/sc_make_data/src/rfdetr/resImgs/{img_pack}'

img_pack = 'caiji'

root_path = fr'/home/work/liwenkai/sc_make_data/src/rfdetr/testImgs/{img_pack}'
out_path = fr'/home/work/liwenkai/sc_make_data/src/rfdetr/resImgs/{img_pack}'
os.makedirs(out_path, exist_ok=True)

for img_name in os.listdir(root_path):
    img_path = os.path.join(root_path, img_name)
    img_out = os.path.join(out_path, img_name)

    image = Image.open(img_path)
    image = resize_and_pad(img_path, target_size=1680)
    # image_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    # cv2.imwrite(img_out, image_cv)  
    detections = model.predict(image, threshold=0.5)#, use_obb=True)

    labels = [
        f"{SC_CLASSES[class_id]} {confidence:.2f}"
        for class_id, confidence
        in zip(detections.class_id, detections.confidence)
    ]

    # annotated_image = visualize_detections(
    #     np.array(image),
    #     detections.class_id,
    #     detections.confidence,
    #     detections.xyxyxyxy,
    #     class_names=classes,
    #     colors=None,  # 可以传入自定义颜色列表
    #     line_thickness=2,
    #     font_scale=0.5,
    #     font_thickness=1
    # )

    annotated_image = image.copy()
    annotated_image = sv.BoxAnnotator().annotate(annotated_image, detections)
    annotated_image = sv.LabelAnnotator().annotate(annotated_image, detections, labels)

    annotated_image.save(img_out)
    # cv2.imwrite(img_out, annotated_image)


