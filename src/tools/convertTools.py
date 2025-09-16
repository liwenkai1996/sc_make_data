import xml.etree.ElementTree as ET
from pathlib import Path
import sys
sys.path.append('./src')
import numpy as np
import math
import cv2 
from config.common import CLASSES


def convert(size, box):
    # print(size, box)
    dw = 1. / size[0]
    dh = 1. / size[1]
    x = (box[0] + box[1]) / 2.0
    y = (box[2] + box[3]) / 2.0
    w = box[1] - box[0]
    h = box[3] - box[2]
    x = x * dw
    w = w * dw
    y = y * dh
    h = h * dh
    return x, y, w, h


def convert_annotation(label_path, xml_path, w, h):
    """
    label_path: yolo标签地址
    xml_path: xml标签地址
    """
    out_file = open(label_path, mode='w')  # 需要保存的txt格式文件路径

    for w, h, b, cls_id in box_iter(xml_path, w, h):
        bb = convert((w, h), b)
        out_file.write(str(cls_id) + " " +
                       " ".join([str(a) for a in bb]) + '\n')


def box_iter(xml_path, w, h):
    """
    label_path: yolo标签地址
    xml_path: xml标签地址
    """
    in_file = open(xml_path, mode='r', encoding='utf-8')  # 读取xml文件路径
    try:
        tree = ET.parse(in_file)
    except Exception as e:
        print(f'parse error input xml path = {xml_path}')
        raise e

    root = tree.getroot()
    if (h == "0" or w == "0"):
        size = root.find('size')
        w = int(size.find('width').text)
        h = int(size.find('height').text)

    for obj in root.iter('object'):
        cls = obj.find('name').text
        if cls not in classes:
            continue
        cls_id = classes.index(cls)
        xml_box = obj.find('bndbox')
        b = (int(float(xml_box.find('xmin').text)), int(float(xml_box.find('xmax').text)), int(float(
            xml_box.find('ymin').text)), int(float(xml_box.find('ymax').text)))
        yield w, h, b, cls_id


def in_bound(box, bound):
    """
    b能否被bound包裹
    """
    if box[0] >= bound[0] and box[1] <= bound[1] and box[2] >= bound[2] and box[3] <= bound[3]:
        return True
    else:
        return False

def overlap_with_region(box, region):   
    """
    框体box是否和区域有交集
    """
    x1, x2,y1, y2 = box
    region_x1, region_x2, region_y1, region_y2 = region
    return (region_x1 < x1 < region_x2 or region_x1 < x2 < region_x2) and (region_y1 < y1 < region_y2 or region_y1 < y2 < region_y2)

def cal_area(bound):
    h = abs(bound[2] - bound[3])
    w = abs(bound[0] - bound[1])

    return w*h


def get_center_area(box, bound=1080):
    xmin, xmax, ymin, ymax = box[0], box[1], box[2], box[3]
    max_offset = bound/2


def calculate_iou(box1, box2):
    # left, top, right, bottom
    xmin1, ymin1, xmax1, ymax1 = box1
    xmin2, ymin2, xmax2, ymax2 = box2
    # 提取矩形框的坐标
    x1, y1, w1, h1 = xmin1, ymin1, xmax1-xmin1, ymax1-ymin1
    x2, y2, w2, h2 = xmin2, ymin2, xmax2-xmin2, ymax2-ymin2

    # 计算矩形框的面积
    area1 = w1 * h1
    area2 = w2 * h2

    # 计算交叉区域的坐标
    intersection_x = max(min(x1 + w1, x2 + w2) - max(x1, x2), 0)
    intersection_y = max(min(y1 + h1, y2 + h2) - max(y1, y2), 0)

    # 计算交叉区域的面积
    intersection_area = intersection_x * intersection_y

    # 计算并集的面积
    union_area = area1 + area2 - intersection_area

    # 计算交并比
    iou = intersection_area / union_area

    return iou

def get_boundary_region(b, img_w, img_h, boundary_ratio=0.2):
    """ 确定框体所在的边界区域 """
    boundary_w = int(img_w * boundary_ratio)
    boundary_h = int(img_h * boundary_ratio)
    
    left_bound = boundary_w
    right_bound = img_w - boundary_w
    w_middle_bound = int(img_w /2)
    top_bound = boundary_h
    bottom_bound = img_h - boundary_h
    h_middle_bound = int(img_h /2)
    
    xmin, xmax,ymin, ymax = b
    
    # 判断框体在哪个边界区域,如果一边在边界，另一边超出了图片尺寸的一半，这种也不考虑
    regions = []
    if xmin < left_bound and xmax < w_middle_bound:    
        regions.append("left")
    if xmax > right_bound and xmin > w_middle_bound:
        regions.append("right")
    if ymin < top_bound and ymax < h_middle_bound:
        regions.append("top")
    if ymax > bottom_bound and ymin > h_middle_bound:
        regions.append("bottom")
    
    return regions


def gaussian_mosaic( img, x1, y1, x2, y2):
    img[y1:y2, x1:x2, 0] = np.random.normal(size=(y2 - y1, x2 - x1))
    img[y1:y2, x1:x2, 1] = np.random.normal(size=(y2 - y1, x2 - x1))
    img[y1:y2, x1:x2, 2] = np.random.normal(size=(y2 - y1, x2 - x1))
    return img

def compute_intersection(left1, top1, right1, bottom1, left2, top2, right2, bottom2):
    """计算两个矩形区域的交集。"""
    ix_left = max(left1, left2)
    iy_top = max(top1, top2)
    ix_right = min(right1, right2)
    iy_bottom = min(bottom1, bottom2)
    
    if ix_left < ix_right and iy_top < iy_bottom:
        return (ix_left, iy_top, ix_right, iy_bottom)
    else:
        return None
    
    
def compute_ratio(left1, top1, right1, bottom1, left2, top2, right2, bottom2):
    area1 = (right1 - left1) * (bottom1 - top1)
    area2 = (right2 - left2) * (bottom2 - top2)
    return area2 / area1 if area1 != 0 else 0



def process_out_of_bounds(value):  #填补始终是5像素的倍数
    if value > 5:
        return int(np.ceil(value / 5) * 5)
    elif value==0:
        return 0
    return 5

def rotate_points(xmin, ymin, xmax, ymax, angle):
    """计算旋转后的四个角点坐标"""
    angle_rad = math.radians(angle)
    cos_angle = math.cos(angle_rad)
    sin_angle = math.sin(angle_rad)

    points = np.array([
        [0, 0],
        [xmax - xmin, 0],
        [xmax - xmin, ymax - ymin],
        [0, ymax - ymin]
    ], dtype=np.float32)

    rotated_points = []
    for point in points:
        x, y = point
        rotated_x = x * cos_angle - y * sin_angle + xmin
        rotated_y = x * sin_angle + y * cos_angle + ymin
        rotated_points.extend([rotated_x, rotated_y])
    return rotated_points


def calculate_out_of_bounds(rotated_points, image_width, image_height):
    """计算越界值"""
    all_x = rotated_points[::2]
    all_y = rotated_points[1::2]
    min_x = min(all_x)
    max_x = max(all_x)
    min_y = min(all_y)
    max_y = max(all_y)
    return max([abs(min(min_x, 0)), max(0, max_x - image_width), abs(min(0, min_y)), max(0, max_y - image_height)])


def normalize_points(rotated_points, bounds_final, image_width, image_height):
    """归一化坐标"""
    new_image_width = image_width + 2 * bounds_final
    new_image_height = image_height + 2 * bounds_final
    new_rotated_points = [p + bounds_final for i, p in enumerate(rotated_points)]
    return [p / new_image_width if i % 2 == 0 else p / new_image_height for i, p in enumerate(new_rotated_points)]


def convert_annotation_obb(txt_path, xml_file, image_width, image_height):
    tree = ET.parse(xml_file)
    root = tree.getroot()

    yoloobb_lines = []
    all_out_of_bounds = []
    all_rotated_points = []

    for obj in root.findall('object'):
        bbox = obj.find('bndbox')
        xmin = float(bbox.find('xmin').text)
        ymin = float(bbox.find('ymin').text)
        xmax = float(bbox.find('xmax').text)
        ymax = float(bbox.find('ymax').text)
        angle = float(obj.find('rotation').text)

        rotated_points = rotate_points(xmin, ymin, xmax, ymax, angle)
        all_rotated_points.append(rotated_points)

        out_of_bounds = calculate_out_of_bounds(rotated_points, image_width, image_height)
        all_out_of_bounds.append(out_of_bounds)

    # 确定最终的 bounds_final
    bounds_final = 0
    if len(all_out_of_bounds)>0:
        max_out_of_bounds = max(all_out_of_bounds)
        bounds_final = process_out_of_bounds(max_out_of_bounds)

    for i, obj in enumerate(root.findall('object')):
        cls = obj.find('name').text
        if cls not in classes:
            continue
        class_index = classes.index(cls)
        rotated_points = all_rotated_points[i]
        normalized_points = normalize_points(rotated_points, bounds_final, image_width, image_height)

        # 构建 YOLO OBB 格式的行
        line = f"{class_index} {' '.join(map(str, normalized_points))}"
        yoloobb_lines.append(line)

     # 生成对应的 txt 文件
            
    with open(txt_path, 'w') as f:
        for line in yoloobb_lines:
            f.write(line + '\n')
    return bounds_final


def pad_image_to_obb_bbox(image_path, bounds_final):
    image = cv2.imread(image_path)
    padded_image = cv2.copyMakeBorder(image, bounds_final, bounds_final, bounds_final, bounds_final, cv2.BORDER_CONSTANT, value=(114, 114, 114))
    height, width = padded_image.shape[:2]
    return padded_image, width, height