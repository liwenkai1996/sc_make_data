import os
import json
from PIL import Image
import numpy as np

def yolo_to_coco(labels_dir, images_dir, output_path, class_list):
    """
    Convert YOLO format labels to COCO JSON format
    
    Args:
        labels_dir (str): 存放YOLO标签文件的文件夹路径
        images_dir (str): 存放对应图片的文件夹路径
        output_path (str): 输出的COCO JSON文件路径
        class_list (list): 类别名称列表，索引对应YOLO类别ID
    """
    
    # 初始化COCO数据结构
    coco_data = {
        "info": {"description": "COCO Dataset"},
        "licenses": [{"name": ""}],
        "categories": [],
        "images": [],
        "annotations": []
    }
    
    # 添加类别信息
    for i, name in enumerate(class_list):
        coco_data["categories"].append({
            "id": i,
            "name": name,
            "supercategory": ""
        })
    
    # 支持的图片格式
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']
    annotation_id = 0
    image_id = 0
    
    # 遍历标签文件夹
    for label_file in os.listdir(labels_dir):
        if not label_file.endswith('.txt'):
            continue
            
        base_name = os.path.splitext(label_file)[0]
        image_path = None
        
        # 查找对应图片文件
        for ext in image_extensions:
            possible_path = os.path.join(images_dir, base_name + ext)
            if os.path.exists(possible_path):
                image_path = possible_path
                break
                
        if not image_path:
            print(f"警告：未找到图片 {base_name}，跳过")
            continue
            
        # 获取图片尺寸
        with Image.open(image_path) as img:
            width, height = img.size
        
        # 添加图片信息
        image_info = {
            "id": image_id,
            "file_name": os.path.basename(image_path),
            "width": width,
            "height": height
        }
        coco_data["images"].append(image_info)
        
        # 解析标签文件
        label_path = os.path.join(labels_dir, label_file)
        with open(label_path, 'r') as f:
            lines = f.readlines()
        
        # 处理每个标注
        for line in lines:
            parts = line.strip().split()
            if len(parts) < 5:
                continue
                
            try:
                # 解析YOLO格式
                class_id = int(parts[0])
                center_x = float(parts[1])
                center_y = float(parts[2])
                bbox_width = float(parts[3])
                bbox_height = float(parts[4])
            except:
                continue
            
            # 转换为COCO坐标格式 [x, y, width, height]
            x = (center_x - bbox_width / 2) * width
            y = (center_y - bbox_height / 2) * height
            w = bbox_width * width
            h = bbox_height * height
            
            # 创建标注字典
            annotation = {
                "id": annotation_id,
                "image_id": image_id,
                "category_id": class_id,
                "bbox": [round(x, 2), round(y, 2), round(w, 2), round(h, 2)],
                "area": round(w * h, 2),
                "iscrowd": 0,
                "segmentation": []  # YOLO格式不含分割信息
            }
            
            coco_data["annotations"].append(annotation)
            annotation_id += 1
        
        image_id += 1
    
    # 保存结果
    with open(output_path, 'w') as f:
        json.dump(coco_data, f, indent=2)
    
    print(f"转换完成！共处理 {image_id} 张图片，{annotation_id} 个标注")

# 使用示例
if __name__ == "__main__":
    # 配置参数（根据实际情况修改）
    types = 'train'  # 'train', 'val', 'test'
    LABELS_DIR = fr"D:\Workspace\createDatasets\sc_datasets\sc_datasets\{types}\labels"      # YOLO标签文件夹路径
    IMAGES_DIR = fr"D:\Workspace\createDatasets\sc_datasets\sc_datasets\{types}\images"      # 对应图片文件夹路径
    OUTPUT_JSON = fr"D:\Workspace\DL\detr\coco_annotations_{types}.json"  # 输出JSON路径
    CLASS_LIST = [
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
                    'bus'
                    ]   # 类别名称列表
    
    yolo_to_coco(LABELS_DIR, IMAGES_DIR, OUTPUT_JSON, CLASS_LIST)