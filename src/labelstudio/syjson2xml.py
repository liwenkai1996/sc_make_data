'''
伞云智慧平台 旋转json转为xml
'''
import os
import xml.etree.ElementTree as ET
from copy import deepcopy
import shutil
import matplotlib.pyplot as plt
import cv2
import sys
sys.path.append('./src')
from tools.fileTools import make_dir
from multiprocessing import Pool
import json
from xml.dom import minidom
import math

def extract_info_from_rotation_json(json_path):
    """
    从单个JSON文件中提取label、points、angle和imagePath信息
    :param json_path: JSON文件的路径
    :return: 提取的labels、points、angles和image_path
    """
    name = []
    boxes = []
    rotation = []
    image_name = None
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        shapes = data.get('shapes', [])
        if shapes:
            for shape in shapes:
                name.append(shape.get('label'))
                pts = shape.get('points', [])
                if len(pts) == 2:  # 假设points列表里有两个点
                    x1, y1 = pts[0]
                    x2, y2 = pts[1]
                    xmin = min(x1, x2)
                    ymin = min(y1, y2)
                    xmax = max(x1, x2)
                    ymax = max(y1, y2)
                    boxes.append([xmin, ymin, xmax, ymax])
                else:
                    print('格式有错误')
                degree = float(shape.get('angle')) * (180 / math.pi)
                
                rotation.append(degree)

        image_name = data.get('imagePath')
    except FileNotFoundError:
        print(f"错误: 文件 {json_path} 未找到！")
    except json.JSONDecodeError:
        print(f"错误: 文件 {json_path} 不是有效的JSON格式！")
    except Exception as e:
        print(f"错误: 处理文件 {json_path} 时发生未知错误: {e}")

    return name, boxes, rotation, image_name


def rotate_point_around_top_left(x, y, top_left_x, top_left_y, angle):
    """
    绕左上角顶点旋转单个点
    :param x: 点的 x 坐标
    :param y: 点的 y 坐标
    :param top_left_x: 左上角顶点的 x 坐标
    :param top_left_y: 左上角顶点的 y 坐标
    :param angle: 旋转角度（弧度）
    :return: 旋转后的点的 x 和 y 坐标
    """
    # 平移到左上角顶点
    translated_x = x - top_left_x
    translated_y = y - top_left_y
    # 旋转
    rotated_x = translated_x * math.cos(-angle) - translated_y * math.sin(-angle)
    rotated_y = translated_x * math.sin(-angle) + translated_y * math.cos(-angle)
    # 平移回原来位置
    final_x = rotated_x + top_left_x
    final_y = rotated_y + top_left_y
    return final_x, final_y


def extract_info_from_json(json_path):
    """
    从单个 JSON 文件中提取 label、points、angle 和 imagePath 信息
    :param json_path: JSON 文件的路径
    :return: 提取的 labels、boxes、rotations 和 image_name
    """
    labels = []
    boxes = []
    rotations = []
    image_name = None
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        shapes = data.get('shapes', [])
        for shape in shapes:
            label = shape.get('label')
            points = shape.get('points', [])
            if len(points) == 4:
                # 检查 points 列表元素的有效性
                if all(len(point) == 2 for point in points):
                    angle = shape.get('direction', 0)
                    # 确保 angle 是弧度制
                    rad_angle = math.radians(angle) if angle > 2 * math.pi else angle
                    top_left_x = points[0][0]  # 左上顶点
                    top_left_y = points[0][1]

                    top_right_x = points[1][0]  # 右上顶点
                    top_right_y = points[1][1]

                    bottom_right_x = points[2][0]  # 右下顶点
                    bottom_right_y = points[2][1]

                    if abs(math.cos(rad_angle)) < 1e-9:
                        # 当除数为 0 时，直接使用坐标差值
                        w = top_right_x - top_left_x
                        h = bottom_right_y - top_right_y
                    else:
                        w = (top_right_x - top_left_x) / math.cos(rad_angle)
                        h = (bottom_right_y - top_right_y) / math.cos(rad_angle)

                    x_min = min([top_left_x, top_left_x + w])
                    y_min = min([top_left_y, top_left_y + h])
                    x_max = max([top_left_x, top_left_x + w])
                    y_max = max([top_left_y, top_left_y + h])

                    # 获取旋转角度
                    boxes.append([x_min, y_min, x_max, y_max])
                else:
                    print(f"警告：{json_path} 中的 shape 点坐标无效，跳过该 shape。")
            else:
                print(f"警告：{json_path} 中的 shape 点数量不是 4，跳过该 shape。")
            labels.append(label)
            rotations.append(angle * (180 / math.pi))
        image_name = data.get('imagePath')
    except FileNotFoundError:
        print(f"错误：文件 {json_path} 未找到。")
    except json.JSONDecodeError:
        print(f"错误：文件 {json_path} 不是有效的 JSON 文件。")
    except Exception as e:
        print(f"错误：处理文件 {json_path} 时发生未知错误：{e}。")
    return labels, boxes, rotations, image_name

def process_json_files(json_path,xml_path, has_rotation):
    """
    遍历指定目录下的所有JSON文件，提取信息
    :param json_path: 包含JSON文件的目录路径
    :param xml_path: 存储xml文件的目录路径
    """

    for root, _, files in os.walk(json_path):
        for file in files:
            if file.endswith('.json'):
                print(rf'start process {file}')
                # if(file!='1ee6f535_0caa_4dae_8a3c_877d7f377a66.json'):
                #     continue
                json_path = os.path.join(root, file)
                if has_rotation:
                    name, boxes, rotate, image_name = extract_info_from_rotation_json(json_path)
                else:
                    name, boxes, rotate, image_name = extract_info_from_json(json_path)
                
                
                file_id =  '.'.join(file.split('.')[:-1])
                label_file = file_id + '.xml'
                label_path = os.path.join(xml_path, label_file)
                make_xml(label_path, name, boxes, rotate, image_name)
                

def make_xml(label_path, name, boxes, rotate, image_name):
    # 创建根节点
    root = ET.Element("annotation")

    # 添加folder子元素
    folder = ET.SubElement(root, "folder")
    folder.text = "./"
    # 添加filename子元素
    filename = ET.SubElement(root, "filename")
    filename.text = image_name

    # 添加path子元素
    path = ET.SubElement(root, "path")
    path.text = './' + image_name

    # 添加source子元素
    source = ET.SubElement(root, "source")
    database = ET.SubElement(source, "database")
    database.text = "Unknown"

    # 添加size子元素
    size = ET.SubElement(root, "size")
    depth = ET.SubElement(size, "depth")
    depth.text = "3"

    # 添加segmented子元素
    segmented = ET.SubElement(root, "segmented")
    segmented.text = "0"

    for idx, obj in enumerate(zip(name, boxes)):
        box = obj[1]
        object_elem = ET.SubElement(root, "object")
        name_elem = ET.SubElement(object_elem, "name")
        name_elem.text = obj[0]
        pose = ET.SubElement(object_elem, "pose")
        pose.text = "Unspecified"
        truncated = ET.SubElement(object_elem, "truncated")
        truncated.text = "0"

        difficult = ET.SubElement(object_elem, "difficult")
        difficult.text = "0"

        rotation = ET.SubElement(object_elem, "rotation")
        rotation.text = str(rotate[idx])

        bndbox = ET.SubElement(object_elem, "bndbox")
        xmin = ET.SubElement(bndbox, "xmin")
        xmin.text = str(box[0])
        ymin = ET.SubElement(bndbox, "ymin")
        ymin.text = str(box[1])
        xmax = ET.SubElement(bndbox, "xmax")
        xmax.text = str(box[2])
        ymax = ET.SubElement(bndbox, "ymax")
        ymax.text = str(box[3])

    # 将ElementTree对象转换为字符串
    xml_string = ET.tostring(root, encoding='utf-8')

    # 使用minidom进行格式化
    reparsed = minidom.parseString(xml_string)
    pretty_xml = reparsed.toprettyxml(indent="  ")

    # 将格式化后的XML写入文件
    with open(label_path, 'w', encoding='utf-8') as f:
        f.write(pretty_xml)
        
 
if __name__ == "__main__":
    # 指定包含JSON文件的目录路径
    name ='xc_process' # 'sanyun_revise'
    key = 'yzc_images'
    # json_path = rf'/mnt/nfs_105/dataset/add_data/{name}/{key}/extract/'
    # xml_path = rf'/mnt/nfs_105/dataset/add_data/{name}/{key}/raw/'
    
    # json_path = rf'/mnt/nfs_105/dataset/old_data/{name}/{key}/extract/'
    # xml_path = rf'/mnt/nfs_105/dataset/old_data/{name}/{key}/raw/'
    
    # json_path = rf'/workspace/data1/caiji/handle_label/caiji/output_jlw/extract/'
    # xml_path = rf'/workspace/data1/caiji/handle_label/caiji/output_jlw/labels_raw/'
    
    # json_path = rf'/workspace/liling/data/obb_test_dataset/xn_process/{key}/extract/'
    # xml_path = rf'/workspace/liling/data/obb_test_dataset/xn_process/{key}/labels_raw/'
    
    json_path = rf'/mnt/nfs_105/dataset/add_data/test_yzc/extract/'
    xml_path = rf'/mnt/nfs_105/dataset/add_data/test_yzc/labels_raw/'
    has_rotation = False   #两种格式，一种两个点加旋转角度，一种直接给四个点
    if os.path.exists(xml_path):
        print(rf'delete folder {xml_path}')
        shutil.rmtree(xml_path)
    print(rf'make folder {xml_path}')
    make_dir(xml_path)
    process_json_files(json_path,xml_path,has_rotation)
    
