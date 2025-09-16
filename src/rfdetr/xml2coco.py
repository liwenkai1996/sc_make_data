import os
import xml.etree.ElementTree as ET
import json
from collections import defaultdict
from pathlib import Path
from multiprocessing import Pool
import time

def get_actual_image_filename(xml_file, image_dir):
    """
    根据XML文件获取对应的实际图片文件名
    
    Args:
        xml_file (Path): XML文件路径
        image_dir (str): 图片目录路径
        
    Returns:
        str: 实际图片文件名，如果找不到则返回None
    """
    xml_stem = xml_file.stem  # XML文件名（不含扩展名）
    image_path = Path(image_dir)
    
    if not image_path.exists():
        return None
    
    # 支持的图片扩展名
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.webp', '.JPG', '.JPEG', '.PNG'}
    
    # 查找匹配的图片文件
    for ext in image_extensions:
        potential_image = image_path / f"{xml_stem}{ext}"
        if potential_image.exists():
            return potential_image.name
    
    # 如果没找到，尝试其他可能的文件名格式
    for image_file in image_path.glob(f"{xml_stem}.*"):
        if image_file.suffix.lower() in image_extensions:
            return image_file.name
    
    return None


def process_single_xml(args):
    """
    处理单个XML文件（用于多进程）
    
    Args:
        args: (xml_file, image_dir, category_mapping)
        
    Returns:
        tuple: (success, image_info, annotations, error_message)
    """
    xml_file, image_dir, category_mapping = args
    
    try:
        tree = ET.parse(xml_file)
        root = tree.getroot()
        
        # 获取实际的图片文件名
        actual_filename = get_actual_image_filename(xml_file, image_dir)
        if actual_filename is None:
            return (False, None, [], f"找不到对应的图片文件: {xml_file.stem}")
        
        # 获取图片尺寸
        width = height = 0
        image_path = Path(image_dir) / actual_filename
        if image_path.exists():
            try:
                from PIL import Image
                with Image.open(image_path) as img:
                    width, height = img.size
            except Exception as e:
                print(f"进程 {os.getpid()}: 无法读取图片尺寸 {actual_filename}: {e}")
        
        # 准备图片信息
        image_info = {
            "file_name": actual_filename,
            "width": width,
            "height": height
        }
        
        # 提取标注信息
        annotations = []
        for obj in root.findall('object'):
            name = obj.find('name')
            if name is None:
                continue
            category_name = name.text
            
            # 只处理指定的类别
            if category_name not in category_mapping:
                continue
            
            # 提取边界框
            bndbox = obj.find('bndbox')
            if bndbox is not None:
                xmin_elem = bndbox.find('xmin')
                ymin_elem = bndbox.find('ymin')
                xmax_elem = bndbox.find('xmax')
                ymax_elem = bndbox.find('ymax')
                
                if all(elem is not None for elem in [xmin_elem, ymin_elem, xmax_elem, ymax_elem]):
                    try:
                        xmin = float(xmin_elem.text)
                        ymin = float(ymin_elem.text)
                        xmax = float(xmax_elem.text)
                        ymax = float(ymax_elem.text)
                        
                        # COCO格式的bbox是 [x, y, width, height]
                        bbox_width = xmax - xmin
                        bbox_height = ymax - ymin
                        
                        # 确保边界框在图片范围内
                        xmin = max(0, xmin)
                        ymin = max(0, ymin)
                        bbox_width = max(0, min(bbox_width, width - xmin)) if width > 0 else bbox_width
                        bbox_height = max(0, min(bbox_height, height - ymin)) if height > 0 else bbox_height
                        
                        annotation = {
                            "category_id": category_mapping[category_name],
                            "bbox": [xmin, ymin, bbox_width, bbox_height],
                            "area": bbox_width * bbox_height,
                            "iscrowd": 0,
                            "segmentation": []
                        }
                        
                        annotations.append(annotation)
                    except ValueError:
                        # 如果坐标不是数字，跳过这个标注
                        continue
        
        print(f"进程 {os.getpid()}: 已处理 {actual_filename} ({len(annotations)} 个标注)", flush=True)
        return (True, image_info, annotations, None)
        
    except ET.ParseError as e:
        return (False, None, [], f"XML解析错误: {e}")
    except Exception as e:
        return (False, None, [], f"处理错误: {e}")


def xml_to_coco(xml_dir, output_json_path, image_dir=None, max_workers=None):
    """
    将XML标签转换为COCO JSON格式（使用多进程）
    
    参数:
    xml_dir: 包含XML文件的目录路径
    output_json_path: 输出的COCO JSON文件路径
    image_dir: 图片文件所在目录
    max_workers: 最大进程数
    """
    
    # 指定的类别及其顺序
    classes = [
        'ground',
        'head',
        'helmet',
        'offground',
        'safebelt',
        'vest',
        'crane',
        'slogan',
        'machine',
        'ship',
        'car',
        'truck',
        'bus',
        'wire',
        'nowire'
    ]
    
    
    
    
    
    # classes = [
    #     'gap',
    #     'ground',
    #     'head',
    #     'helmet',
    #     'offground',
    #     'safebelt',
    #     'vest',
    #     'puddle',
    #     'crane',
    #     'tower_crane',
    #     'hook',
    #     'machine',
    #     'ship',
    #     'slogan',
    #     'fire',
    #     'smoke',
    #     'buoy',
    #     'hole_safety',
    #     'hole_unsafety',
    #     'rebar',
    #     'scar',
    #     'wire',
    #     'nowire',
    #     'car',
    #     'truck',
    #     'bus',
    #     'cow',
    #     'sheep',
    #     'cone',
    #     'gantry',
    #     'other',
    #     'straight_sign',
    #     'left_sign', 
    #     'right_sign',
    #     'straight_left_sign',
    #     'straight_right_sign',
    #     'turn_sign',
    #     'straight_turn_sign',
    #     'traffic_light',
    #     'bike',
    #     'electric_bike',
    #     'crosswalk',
    #     'camera',
    # ]

    # 创建类别名称到ID的映射（按指定顺序）
    category_mapping = {name: idx for idx, name in enumerate(classes)}
    
    # COCO数据结构
    coco_data = {
        "info": {
            "description": "Dataset converted from XML to COCO format",
            "version": "1.0",
            "year": 2024,
        },
        "licenses": [{"name": "Unknown"}],
        "categories": [],
        "images": [],
        "annotations": []
    }
    
    # 填充categories字段（按指定顺序）
    for idx, cat_name in enumerate(classes):
        coco_data["categories"].append({
            "id": idx,
            "name": cat_name,
            "supercategory": ""
        })
    
    # 收集所有XML文件
    xml_files = list(Path(xml_dir).glob("*.xml"))
    
    if not xml_files:
        print(f"错误: 在 {xml_dir} 中没有找到XML文件")
        return
    
    print(f"找到 {len(xml_files)} 个XML文件")
    
    # 设置进程数
    if max_workers is None:
        import multiprocessing as mp
        max_workers = min(mp.cpu_count(), len(xml_files))
    
    # 如果文件数量很少，减少进程数
    if len(xml_files) < max_workers:
        max_workers = min(len(xml_files), 4)
        print(f"文件数量较少，调整为 {max_workers} 个进程")
    
    # 准备参数列表
    args_list = [(xml_file, image_dir, category_mapping) for xml_file in xml_files]
    
    print(f"开始多进程处理，使用 {max_workers} 个进程...")
    start_time = time.time()
    
    # 使用Pool格式的多进程
    pool = Pool(max_workers)
    
    try:
        # 使用map执行多进程任务
        results = pool.map(process_single_xml, args_list)
        
        # 统计结果
        success_count = 0
        failed_count = 0
        all_images = []
        all_annotations = []
        annotation_id = 1
        
        for success, image_info, annotations, error in results:
            if success:
                success_count += 1
                # 设置图片ID
                image_info["id"] = len(all_images) + 1
                all_images.append(image_info)
                
                # 设置标注ID并关联到图片
                for annotation in annotations:
                    annotation["id"] = annotation_id
                    annotation["image_id"] = image_info["id"]
                    all_annotations.append(annotation)
                    annotation_id += 1
            else:
                failed_count += 1
                print(f"处理失败: {error}")
        
        # 填充数据
        coco_data["images"] = all_images
        coco_data["annotations"] = all_annotations
        
        print(f"处理完成: 成功 {success_count}, 失败 {failed_count}")
        
    except Exception as e:
        print(f"❌ 多进程执行出错: {e}", flush=True)
    
    finally:
        # 关闭进程池
        pool.close()
        pool.join()
    
    end_time = time.time()
    print(f"处理耗时: {end_time - start_time:.2f}秒")
    
    # 保存到JSON文件
    with open(output_json_path, 'w', encoding='utf-8') as f:
        json.dump(coco_data, f, ensure_ascii=False, indent=2)
    
    print(f"转换完成！共处理 {len(xml_files)} 个XML文件")
    print(f"生成 {len(coco_data['images'])} 个图片记录")
    print(f"生成 {len(coco_data['annotations'])} 个标注")
    print(f"包含类别: {', '.join(classes)}")
    print(f"输出文件: {output_json_path}")


# 使用示例
if __name__ == "__main__":
    key = 'train'
    # 设置路径
    xml_directory = rf"/workspace/data1/dataset_vit/yzc_zc_test/yzc_zc_vit_test/output/labels/{key}"  # XML标签文件目录
    output_json = rf"/workspace/data1/dataset_vit/yzc_zc_test/yzc_zc_vit_test/output/images/{key}/_annotations.coco.json"  # 输出的COCO JSON文件
    image_directory = rf"/workspace/data1/dataset_vit/yzc_zc_test/yzc_zc_vit_test/output/images/{key}"  # 图片文件目录
    
    # 执行转换
    xml_to_coco(xml_directory, output_json, image_directory, max_workers=48)