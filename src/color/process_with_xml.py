import os
import cv2
import numpy as np
import xml.etree.ElementTree as ET
from pathlib import Path
from tqdm import tqdm

'''
1、将黄色安全帽转换为蓝色白色红色粉色  用HSV值转换
    黄色 H 10-35 其他不变
    蓝色 H100-135 其他不变
    白色 H不变 S 20-30
    粉色 155-175 其他不变


'''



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

def shift_hue(img_bgr, h_range_src=(0, 35), h_range_dst=(100, 135)):
    """平移H分量"""
    img_hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(img_hsv)
    mask = (h >= h_range_src[0]) & (h <= h_range_src[1])
    shift = h_range_dst[0] - h_range_src[0]
    h_new = h.copy()
    h_new[mask] = np.clip(h[mask] + shift, h_range_dst[0], h_range_dst[1])
    img_hsv_shifted = cv2.merge([h_new, s, v])
    img_bgr_shifted = cv2.cvtColor(img_hsv_shifted, cv2.COLOR_HSV2BGR)
    return img_bgr_shifted

def to_desaturate_by_hue(img_bgr, h_range=(0, 35), s_low=20, s_high=30):
    """H在指定区间的像素S分量随机赋值到指定区间"""
    img_hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(img_hsv)
    mask = (h >= h_range[0]) & (h <= h_range[1])
    s_new = s.copy()
    random_s = np.random.randint(s_low, s_high + 1, size=s.shape, dtype=s.dtype)
    s_new[mask] = random_s[mask]
    img_hsv_out = cv2.merge([h, s_new, v])
    img_bgr_out = cv2.cvtColor(img_hsv_out, cv2.COLOR_HSV2BGR)
    return img_bgr_out

def process_region_with_method(region, method='shift', **kwargs):
    """对区域应用指定的处理方法"""
    if method == 'shift':
        return shift_hue(region, **kwargs)
    elif method == 'desaturate':
        return to_desaturate_by_hue(region, **kwargs)
    else:
        raise ValueError(f"未知的处理方法: {method}")

def create_boundary_mask(bbox, img_shape, feather=10):
    """创建边界渐变掩码，只在矩形边界周围做过渡"""
    xmin, ymin, xmax, ymax = bbox
    mask = np.zeros(img_shape[:2], dtype=np.float32)
    
    # 内部区域保持1.0（完全处理）
    mask[ymin+feather:ymax-feather, xmin+feather:xmax-feather] = 1.0
    
    # 边界区域做渐变
    for i in range(feather):
        # 上边界
        if ymin+i < ymax-i:
            mask[ymin+i, xmin:xmax] = (i+1) / (feather+1)
        # 下边界
        if ymax-i-1 > ymin+i:
            mask[ymax-i-1, xmin:xmax] = (i+1) / (feather+1)
        # 左边界
        if xmin+i < xmax-i:
            mask[ymin:ymax, xmin+i] = np.maximum(mask[ymin:ymax, xmin+i], (i+1) / (feather+1))
        # 右边界
        if xmax-i-1 > xmin+i:
            mask[ymin:ymax, xmax-i-1] = np.maximum(mask[ymin:ymax, xmax-i-1], (i+1) / (feather+1))
    
    return mask

def blend_regions(original_region, processed_region, mask):
    """使用掩码混合原始区域和处理后的区域"""
    # 确保掩码是3通道
    if len(mask.shape) == 2:
        mask = np.stack([mask] * 3, axis=2)
    
    # 混合
    blended = original_region * (1 - mask) + processed_region * mask
    return blended.astype(np.uint8)

def create_expanded_mask(bbox, img_shape, expand_pixels=10):
    """创建扩展掩码：矩形内部完全处理，扩展区域做渐变"""
    xmin, ymin, xmax, ymax = bbox
    
    # 扩展边界
    exp_xmin = max(0, xmin - expand_pixels)
    exp_ymin = max(0, ymin - expand_pixels)
    exp_xmax = min(img_shape[1], xmax + expand_pixels)
    exp_ymax = min(img_shape[0], ymax + expand_pixels)
    
    mask = np.zeros(img_shape[:2], dtype=np.float32)
    
    # 原始矩形区域：完全处理（mask=1.0）
    mask[ymin:ymax, xmin:xmax] = 1.0
    
    # 扩展区域：做渐变过渡
    for i in range(expand_pixels):
        # 上扩展
        if ymin-i-1 >= exp_ymin:
            mask[ymin-i-1, xmin:xmax] = (expand_pixels-i) / expand_pixels
        # 下扩展
        if ymax+i < exp_ymax:
            mask[ymax+i, xmin:xmax] = (expand_pixels-i) / expand_pixels
        # 左扩展
        if xmin-i-1 >= exp_xmin:
            mask[ymin:ymax, xmin-i-1] = np.maximum(mask[ymin:ymax, xmin-i-1], (expand_pixels-i) / expand_pixels)
        # 右扩展
        if xmax+i < exp_xmax:
            mask[ymin:ymax, xmax+i] = np.maximum(mask[ymin:ymax, xmax+i], (expand_pixels-i) / expand_pixels)
    
    return mask

def process_image_with_xml(image_path, xml_path, target_classes, output_dir, method='shift', expand_pixels=10, **kwargs):
    """处理单张图片：解析XML，对指定类别区域应用颜色处理，保存全图"""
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
    
    # 处理指定类别的区域
    for i, obj in enumerate(objects):
        if obj['class_name'] in target_classes:
            xmin, ymin, xmax, ymax = obj['bbox']
            
            # 创建扩展掩码
            mask = create_expanded_mask((xmin, ymin, xmax, ymax), image.shape, expand_pixels)
            
            # 对整个扩展区域应用处理
            expanded_region = image[ymin-expand_pixels:ymax+expand_pixels, xmin-expand_pixels:xmax+expand_pixels]
            processed_expanded = process_region_with_method(expanded_region, method, **kwargs)
            
            # 使用掩码混合
            mask_region = mask[ymin-expand_pixels:ymax+expand_pixels, xmin-expand_pixels:xmax+expand_pixels]
            blended_region = blend_regions(expanded_region, processed_expanded, mask_region)
            
            # 将混合后的区域放回原图
            image[ymin-expand_pixels:ymax+expand_pixels, xmin-expand_pixels:xmax+expand_pixels] = blended_region
    
    # 保存处理后的全图（使用原始文件名）
    output_path = os.path.join(output_dir, f"{base_name}.jpg")
    cv2.imwrite(output_path, image)
    return output_path

def process_images_with_xml(images_dir, xml_dir, output_dir, target_classes, method='shift', max_images=10, **kwargs):
    """
    批量处理图片：结合XML标注，对指定类别区域进行颜色处理，保存全图
    
    参数:
        images_dir (str): 图片目录路径
        xml_dir (str): XML标注文件目录路径
        output_dir (str): 输出目录路径
        target_classes (list): 需要处理的类别列表
        method (str): 处理方法 ('shift', 'desaturate')
        max_images (int): 最大处理图片数量
        **kwargs: 传递给处理方法的参数
    """
    # 获取所有图片路径
    image_paths = sorted([p for p in Path(images_dir).iterdir() if p.is_file()])
    
    print(f"找到 {len(image_paths)} 张图片")
    print(f"处理类别: {', '.join(target_classes)}")
    print(f"处理方法: {method}")
    print(f"只处理包含目标类别的图片，最多处理 {max_images} 张")
    
    processed_count = 0
    
    # 处理每张图片
    for image_path in tqdm(image_paths, desc="处理图片"):
        # 如果已经处理够了，就停止
        if processed_count >= max_images:
            break
            
        # 构建对应的XML文件路径
        xml_name = image_path.stem + '.xml'
        xml_path = Path(xml_dir) / xml_name
        
        # 检查XML文件是否存在
        if not xml_path.exists():
            print(f"警告: 图片 {image_path} 对应的XML文件 {xml_path} 不存在，跳过")
            continue
        
        # 检查XML中是否包含目标类别
        try:
            objects = parse_xml(xml_path)
            has_target_class = any(obj['class_name'] in target_classes for obj in objects)
            
            if not has_target_class:
                print(f"跳过 {image_path.name}: 不包含目标类别")
                continue
                
        except Exception as e:
            print(f"解析XML {xml_path} 时出错: {e}")
            continue
        
        # 处理图片
        try:
            output_path = process_image_with_xml(
                image_path, 
                xml_path, 
                target_classes, 
                output_dir,
                method,
                **kwargs
            )
            processed_count += 1
            print(f"已处理 ({processed_count}/{max_images}): {image_path.name} -> {output_path}")
        except Exception as e:
            print(f"处理 {image_path.name} 时出错: {e}")
    
    print(f"处理完成，共处理了 {processed_count} 张包含目标类别的图片，结果已保存到 {output_dir}")

if __name__ == "__main__":
    # 配置参数
    images_dir = "/mnt/nfs_105/dataset_new/zengceng/images_raw/"
    xml_dir = "/mnt/nfs_105/dataset_new/handle_label/zengceng/labels_raw/"
    output_dir = "/home/work/liwenkai/sc_make_data/zengceng_helmet/processed_with_xml"
    target_classes = ["helmet"]
    
    # 示例：使用shift方法
    process_images_with_xml(
        images_dir=images_dir,
        xml_dir=xml_dir,
        output_dir=output_dir,
        target_classes=target_classes,
        method='shift',
        max_images=40,
        expand_pixels=3,  # 扩展像素数
        h_range_src=(15, 35),
        h_range_dst=(100, 135)
        # h_range_dst=(155, 175)
    )
    
    # 示例：使用desaturate方法
    process_images_with_xml(
        images_dir=images_dir,
        xml_dir=xml_dir,
        output_dir=output_dir + "_desaturate",
        target_classes=target_classes,
        method='desaturate',
        max_images=40,
        expand_pixels=3,  # 扩展像素数
        h_range=(15, 35),
        s_low=20,
        s_high=30
    ) 