import os
import cv2
import xml.etree.ElementTree as ET
from pathlib import Path
from tqdm import tqdm

def parse_xml(xml_path):
    """解析XML文件，提取类别和边界框信息"""
    tree = ET.parse(xml_path)
    root = tree.getroot()
    
    objects = []
    for obj in root.findall('object'):
        class_name = obj.find('name').text
        bbox = obj.find('bndbox')
        xmin = int(float(bbox.find('xmin').text))
        ymin = int(float(bbox.find('ymin').text))
        xmax = int(float(bbox.find('xmax').text))
        ymax = int(float(bbox.find('ymax').text))
        
        objects.append({
            'class_name': class_name,
            'bbox': (xmin, ymin, xmax, ymax)
        })
    
    return objects

def extract_and_save_regions(image_path, xml_path, target_classes, output_dir):
    """从图片中提取指定类别的区域并保存"""
    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)
    
    # 读取图片
    image = cv2.imread(str(image_path))
    if image is None:
        print(f"警告: 无法读取图片 {image_path}")
        return
    
    # 解析XML
    objects = parse_xml(xml_path)
    
    # 图片基础名称（不带扩展名）
    base_name = image_path.stem
    
    # 提取并保存指定类别的区域
    for i, obj in enumerate(objects):
        if obj['class_name'] in target_classes:
            xmin, ymin, xmax, ymax = obj['bbox']
            
            # 提取区域
            region = image[ymin:ymax, xmin:xmax]
            
            # 保存区域
            output_path = os.path.join(
                output_dir, 
                f"{base_name}_{obj['class_name']}_{i}.jpg"
            )
            cv2.imwrite(output_path, region)

def extract_objects_from_images(images_dir, xml_dir, output_dir, target_classes, image_ext='.jpg'):
    """
    从多个图片中提取指定类别的区域
    
    参数:
        images_dir (str): 图片目录路径
        xml_dir (str): XML标注文件目录路径
        output_dir (str): 输出目录路径
        target_classes (list): 需要提取的类别列表
        image_ext (str): 图片文件扩展名，默认为'.jpg'
    """
    # 获取所有图片路径
    image_paths = sorted([p for p in Path(images_dir).iterdir() if p.is_file()])
    
    print(f"找到 {len(image_paths)} 张图片")
    print(f"提取类别: {', '.join(target_classes)}")
    
    # 处理每张图片
    for image_path in tqdm(image_paths, desc="处理图片"):
        # 构建对应的XML文件路径
        xml_name = image_path.stem + '.xml'
        xml_path = Path(xml_dir) / xml_name
        
        # 检查XML文件是否存在
        if not xml_path.exists():
            print(f"警告: 图片 {image_path} 对应的XML文件 {xml_path} 不存在，跳过")
            continue
        
        # 提取并保存区域
        extract_and_save_regions(
            image_path, 
            xml_path, 
            target_classes, 
            output_dir
        )
    
    print(f"处理完成，提取的区域已保存到 {output_dir}")

# 示例使用
if __name__ == "__main__":
    # 示例参数，根据实际情况修改
    images_dir = "/mnt/nfs_105/dataset_new/zengceng/images_raw/"
    xml_dir = "/mnt/nfs_105/dataset_new/handle_label/zengceng/labels_raw/"
    output_dir = "/home/work/liwenkai/sc_make_data/zengceng_vset/object/"
    target_classes = ["vest"]
    
    # 调用函数提取对象
    extract_objects_from_images(
        images_dir=images_dir,
        xml_dir=xml_dir,
        output_dir=output_dir,
        target_classes=target_classes
    )    