import os
import shutil
from typing import List, Tuple
from collections import namedtuple
from dataclasses import dataclass, field

ResCompare = namedtuple('ResCompare', ['res', 'gt_box', 'gt_label', 'pre_box', 'pre_label','pre_conf'])

@dataclass
class DiffInfo:
    img_name: str
    xml_name: str
    # width: int
    # height: int
    depth: int = 3
    compare_pass: int = 0
    compare_failed: int = 0
    gt_failed: List[ResCompare] = field(default_factory=list)
    pre_failed: List[ResCompare] = field(default_factory=list)

# 文件处理
def mkdir(path: str):
    if not os.path.exists(path):
        os.mkdir(path)

def get_file_names(doc_path: str):
    """
    获取目录下图片或标签文件id集合
    """
    res_set = set()
    for x in os.listdir(doc_path):
        split = x.split('.')
        split.pop(-1)
        x = '.'.join(split)
        res_set.add(x)
    return res_set


def iter_file_id(doc_path:str):
    """
    获取文件迭代, 返回文件id、文件名、文件路径
    """
    for label_file in os.listdir(doc_path):
        split = label_file.split('.')
        split.pop(-1)
        file_id = '.'.join(split)
        yield file_id, label_file, os.path.join(doc_path, label_file)

def move_unexpect_file(expect_list: List[str], src_path: str, dst_path: str=None) -> set:
    """
    移动不要的文件到新目录

    Args:
        expect_list (List[str]): 期望文件目录, 不在里面的文件转移到dst_path
        src_path (str): 需要检测的文件路径
        dst_path (str, optional): 需要移动的文件存放地址, 置空则删除文件. Defaults to None.

    Returns:
        set: 删除的文件名集合
    """
    if dst_path:
        mkdir(dst_path)

    del_set = set()
    for file_id, file_name, file_path in iter_file_id(src_path):
        if file_id in expect_list: continue
        del_set.add(file_name)
        if dst_path:
            tmp_label_move_path = os.path.join(dst_path, file_name)
            shutil.move(file_path, tmp_label_move_path)
        else:
            os.remove(file_path)
    
    return del_set

def same_imgs_labels(img_path: str, label_path: str, img_move_path: str, label_move_path: str):
    """
    图片数与标签数一致
    """
    label_names = get_file_names(label_path)
    img_names = get_file_names(img_path)

    inter_names = label_names & img_names

    print('图片数量: ', len(img_names))
    print('标签数量：', len(label_names))
    print('图片、标签交集数量：', len(inter_names))

    del_labels = move_unexpect_file(inter_names, label_path, label_move_path)
    del_imgs = move_unexpect_file(inter_names, img_path, img_move_path)

    if label_move_path and img_move_path:
        print(f'{len(del_labels)}个标签文件被转移到临时目录：{label_move_path}')
        print(f'{len(del_imgs)}个图片文件被转移到临时目录：{img_move_path}')
    else:
        print(f'{len(del_labels)}个标签文件被删除')
        print(f'{len(del_imgs)}个图片文件被删除')

# 标签处理
def fix_xml_names(file_path: str, name_list: List[str], fix_rule: dict) -> dict:
    """
    标签名称变更, 不在name_list里面的标签按照fix_rule修改

    Args:
        file_path (str): xml路径
        name_list (List[str]): 标签名称
        fix_rule (dict): 修改字典
    Returns:
        dict: 标签统计
    """
    import xml.etree.ElementTree as ET

    # res = [0] * len(name_list)
    res = dict()
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        objects_to_remove = []

        for obj in root.iter('object'):
            name_element = obj.find('name')
            if name_element is not None:
                # 标签统计
                res[name_element.text] = res.get(name_element.text, 0) + 1
                if name_element.text in name_list: continue
                if name_element.text in fix_rule.keys():
                    name_element.text = fix_rule[name_element.text]
                else:
                    # raise f'unexpected label name: {name_element.text} in {file_path}'
                    print(f'unexpected label name: {name_element.text} in {file_path}, deleted')
                    objects_to_remove.append(obj)
            else:
                raise f'no label element in {file_path}'

        for obj in objects_to_remove:
            root.remove(obj)    
            
        tree.write(file_path)
    except Exception as e:
        print(f'Error processing {file_path}: {str(e)}')
    return res

def convert_xml2yolo(size, box):
    """
    xml框体转yolo计算
    """
    dw = 1./size[0]
    dh = 1./size[1]
    x = (box[0] + box[1])/2.0 - 1
    y = (box[2] + box[3])/2.0 - 1
    w = box[1] - box[0]
    h = box[3] - box[2]
    return [x*dw, y*dh, w*dw, h*dh]

def xml_to_yolo(xml_file, yolo_file, class_dict):
    """
    xml文件转yolo
    """
    import xml.etree.ElementTree as ET
    tree = ET.parse(xml_file)
    root = tree.getroot()
    size = root.find('size')
    w = int(size.find('width').text)
    h = int(size.find('height').text)
    
    with open(yolo_file, mode='w', encoding='utf-8') as f:
        for obj in root.iter('object'):
            cls = obj.find('name').text
            try:
                cls = class_dict[cls]
            except:
                print(f'error cls {cls} in {xml_file}')
                continue
            xmlbox = obj.find('bndbox')
            b = (float(xmlbox.find('xmin').text), float(xmlbox.find('xmax').text),
                float(xmlbox.find('ymin').text), float(xmlbox.find('ymax').text))
            bb = convert_xml2yolo((w, h), b)
            res = ' '.join([str(x) for x in [cls] + bb]) + '\n'
            f.write(res)


def get_xml_obj(xml_file: str) -> Tuple[List[float], List[str]]:
    """
    获取xml里面的box和label

    Args:
        xml_file (str): xml文件

    Returns:
        tuple[List[float], List[str]]: boxes, labels
    """
    import xml.etree.ElementTree as ET

    tree = ET.parse(xml_file)
    root = tree.getroot()
    boxes = []
    labels = []

    for obj in root.iter('object'):
        bbox = obj.find('bndbox')
        name = obj.find('name')
        xmin = float(bbox.find('xmin').text)
        ymin = float(bbox.find('ymin').text)
        xmax = float(bbox.find('xmax').text)
        ymax = float(bbox.find('ymax').text)
        boxes.append([xmin, ymin, xmax, ymax])
        labels.append(name.text)
    
    return boxes, labels

def create_xml_from_rescompares(diff_info: DiffInfo, root_path: str, output_file: str, ignore: List=None):
    import xml.etree.ElementTree as ET
    import xml.dom.minidom
    import cv2

    def prettify(elem):
        """返回一个漂亮打印的XML字符串用于元素."""
        rough_string = ET.tostring(elem, 'utf-8')
        reparsed = xml.dom.minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ")

    root = ET.Element("annotations")

    # 添加图像基本信息
    ET.SubElement(root, "folder").text = './images_select'
    ET.SubElement(root, "filename").text = f'images_select/{diff_info.img_name}'
    ET.SubElement(root, "path").text = f'./images_select/{diff_info.img_name}'

    source = ET.SubElement(root, "source")
    ET.SubElement(source, "database").text = "Unknown"

    size = ET.SubElement(root, "size")
    # 读取图片
    img = cv2.imread(os.path.join(root_path, diff_info.img_name))
    if img is not None:
        h, w, d = img.shape
        ET.SubElement(size, "width").text = str(w)
        ET.SubElement(size, "height").text = str(h)
        ET.SubElement(size, "depth").text = str(d)
    else:
        print(f"Warning: Unable to read image at {diff_info.img_name}")
    
    ET.SubElement(root, "segmented").text = "0"

    for res_compare in diff_info.gt_failed:
        if ignore:
            if res_compare.pre_label in ignore: continue
        object_elem = ET.SubElement(root, "object")
        ET.SubElement(object_elem, "name").text = res_compare.pre_label + "_pre"
        bndbox = ET.SubElement(object_elem, "bndbox")
        ET.SubElement(bndbox, "xmin").text = str(res_compare.pre_box[0])
        ET.SubElement(bndbox, "ymin").text = str(res_compare.pre_box[1])
        ET.SubElement(bndbox, "xmax").text = str(res_compare.pre_box[2])
        ET.SubElement(bndbox, "ymax").text = str(res_compare.pre_box[3])

    for res_compare in diff_info.pre_failed:
        if ignore:
            if res_compare.pre_label in ignore: continue
        object_elem = ET.SubElement(root, "object")
        ET.SubElement(object_elem, "name").text = res_compare.gt_label + "_gt"
        bndbox = ET.SubElement(object_elem, "bndbox")
        ET.SubElement(bndbox, "xmin").text = str(res_compare.gt_box[0])
        ET.SubElement(bndbox, "ymin").text = str(res_compare.gt_box[1])
        ET.SubElement(bndbox, "xmax").text = str(res_compare.gt_box[2])
        ET.SubElement(bndbox, "ymax").text = str(res_compare.gt_box[3])
    
    # 生成美化后的XML字符串
    formatted_xml = prettify(root)
    # 写入到文件
    with open(output_file, 'w') as f:
        f.write(formatted_xml)

    # # 将构建的XML树写入文件
    # tree = ET.ElementTree(root)
    # tree = prettify(tree)
    # tree.write(output_file)


# iou计算
def bbox_iou(box1, box2):
    # 计算两个边界框的交并比
    x1, y1, x2, y2 = max(box1[0], box2[0]), max(box1[1], box2[1]), min(box1[2], box2[2]), min(box1[3], box2[3])
    intersection = max(0, x2 - x1) * max(0, y2 - y1)
    box1_area = (box1[2] - box1[0]) * (box1[3] - box1[1])
    box2_area = (box2[2] - box2[0]) * (box2[3] - box2[1])
    union = box1_area + box2_area - intersection
    return intersection / union if union != 0 else 0

def bbox_contain(big_box, small_box):
    """
    计算小框是否被大框包含，以及包含百分比。

    参数：
        big_box: tuple，大框 (x_min, y_min, x_max, y_max)
        small_box: tuple，小框 (x_min, y_min, x_max, y_max)

    返回：
        包含状态 (bool), 包含百分比 (float)
    """
    # 计算大框和小框的交集
    inter_x_min = max(big_box[0], small_box[0])
    inter_y_min = max(big_box[1], small_box[1])
    inter_x_max = min(big_box[2], small_box[2])
    inter_y_max = min(big_box[3], small_box[3])

    # 如果没有交集，返回 0
    if inter_x_min >= inter_x_max or inter_y_min >= inter_y_max:
        return False, 0.0

    # 计算交集面积
    intersection_area = (inter_x_max - inter_x_min) * (inter_y_max - inter_y_min)

    # 计算小框面积
    small_box_area = (small_box[2] - small_box[0]) * (small_box[3] - small_box[1])

    # 计算包含百分比
    containment_percentage = intersection_area / small_box_area

    # 判断是否完全包含
    is_contained = containment_percentage == 1.0

    return is_contained, containment_percentage


#先比较标签在计算iou
def compare_boxes(gt_boxes, gt_labels, pre_boxes, pre_labels, pre_confs, thresh=0.9):
    """
    比较标签与预测的差异, iou比较

    Args:
        gt_boxes (_type_): _description_
        gt_labels (_type_): _description_
        pre_boxes (_type_): _description_
        pre_labels (_type_): _description_
        pre_confs (_type_): _description_
        thresh (float, optional): _description_. Defaults to 0.9.

    Returns:
        _type_: _description_
    """    
    results = []
    # 用于记录每个预测框是否找到匹配
    matched_pred = [False] * len(pre_boxes)

    # 检查每个真实标记是否在预测中找到匹配
    for gt_box, gt_label in zip(gt_boxes, gt_labels):
        matched = False
        for idx, (pre_box, pre_label, pre_conf) in enumerate(zip(pre_boxes, pre_labels,pre_confs)):
            pre_conf = float(pre_conf)
            if gt_label == pre_label:
                iou = bbox_iou(gt_box, pre_box)
                if iou > thresh:
                    matched = True
                    matched_pred[idx] = True  # 标记这个预测框已被匹配
                    res = ResCompare(res=True, gt_box=gt_box, gt_label=gt_label, pre_box=pre_box, pre_label=pre_label,pre_conf=pre_conf)
                    results.append(res)
                    break
        if not matched:
            res = ResCompare(res=False, gt_box=gt_box, gt_label=gt_label, pre_box=None, pre_label=None,pre_conf=None)
            results.append(res)

    # 检查未匹配的预测标记
    for idx, (pre_box, pre_label,pre_conf) in enumerate(zip(pre_boxes, pre_labels,pre_confs)):
        pre_conf = float(pre_conf)
        if not matched_pred[idx]:
            res = ResCompare(res=False, gt_box=None, gt_label=None, pre_box=pre_box, pre_label=pre_label,pre_conf=pre_conf)
            results.append(res)

    return results


def compare_boxes_sec(gt_boxes, gt_labels, pre_boxes, pre_labels, pre_confs, thresh=0.9, extra_list=[]):
    """
    比较标签与预测的差异, iou比较

    Args:
        gt_boxes (_type_): _description_
        gt_labels (_type_): _description_
        pre_boxes (_type_): _description_
        pre_labels (_type_): _description_
        pre_confs (_type_): _description_
        thresh (float, optional): _description_. Defaults to 0.9.
        extra_list: focus class

    Returns:
        _type_: _description_
    """    
    results = []

    # 检查每个真实标记是否在预测中找到匹配
    pre_labels_matchs = [False] * len(pre_labels)  #预测标签被获取后不在重复使用
    for gt_box, gt_label in zip(gt_boxes, gt_labels):
        is_match = False
        for idx, (pre_box, pre_label, pre_conf) in enumerate(zip(pre_boxes, pre_labels,pre_confs)):
            if(pre_labels_matchs[idx]==True):
                continue
            pre_conf = float(pre_conf)
            iou = bbox_iou(gt_box, pre_box)
            if gt_label in extra_list or pre_label in extra_list:    #关注的类别先比较标签，后比较iou
                if gt_label == pre_label:
                    if iou > thresh:
                        res = ResCompare(res=True, gt_box=gt_box, gt_label=gt_label, pre_box=pre_box, pre_label=pre_label,pre_conf=pre_conf)
                        results.append(res)
                        is_match = True
                        pre_labels_matchs[idx] =True
                        break
                
            else:     
                if iou > thresh:
                    if gt_label == pre_label:
                        is_match = True
                        res = ResCompare(res=True, gt_box=gt_box, gt_label=gt_label, pre_box=pre_box, pre_label=pre_label,pre_conf=pre_conf)
                        results.append(res)
                        pre_labels_matchs[idx] =True
                        break
        if not is_match:           
            #都没匹配上
            res = ResCompare(res=False, gt_box=gt_box, gt_label=gt_label, pre_box=None, pre_label=None,pre_conf=None)
            results.append(res)

    return results


def compare_boxes_thi(gt_boxes, gt_labels, pre_boxes, pre_labels, pre_confs, thresh=0.9):
    """
    比较标签与预测的差异, iou比较

    Args:
        gt_boxes (_type_): _description_
        gt_labels (_type_): _description_
        pre_boxes (_type_): _description_
        pre_labels (_type_): _description_
        pre_confs (_type_): _description_
        thresh (float, optional): _description_. Defaults to 0.9.

    Returns:
        _type_: _description_
    """    
    results = []

    # 检查每个真实标记是否在预测中找到匹配
    pre_labels_matchs = [False] * len(pre_labels)  #预测标签被获取后不在重复使用
    for gt_box, gt_label in zip(gt_boxes, gt_labels):
        is_match = False
        for idx, (pre_box, pre_label, pre_conf) in enumerate(zip(pre_boxes, pre_labels,pre_confs)):
            if(pre_labels_matchs[idx]==True):
                continue
            pre_conf = float(pre_conf)
            iou = bbox_iou(gt_box, pre_box)
            
            if iou > thresh:
                if gt_label == pre_label:
                    is_match = True
                    res = ResCompare(res=True, gt_box=gt_box, gt_label=gt_label, pre_box=pre_box, pre_label=pre_label,pre_conf=pre_conf)
                    results.append(res)
                    pre_labels_matchs[idx] =True
                    break
                elif gt_label != pre_label:
                    is_match = True
                    res = ResCompare(res=False, gt_box=gt_box, gt_label=gt_label, pre_box=pre_box, pre_label=pre_label,pre_conf=pre_conf)
                    results.append(res)
                    pre_labels_matchs[idx] =True
                    break
                    
        if not is_match:           
            #都没匹配上
            res = ResCompare(res=False, gt_box=gt_box, gt_label=gt_label, pre_box=None, pre_label=None,pre_conf=None)
            results.append(res)

    return results


# 画图
def draw_boxes_from_xml(xml_file, img_file, output_img_file):
    import xml.etree.ElementTree as ET
    import cv2
    # 读取XML文件
    tree = ET.parse(xml_file)
    root = tree.getroot()

    # 读取图像文件
    img = cv2.imread(img_file)

    # 遍历XML文件中的每个对象
    for obj in root.findall('object'):
        # 读取边界框坐标
        xmin = int(float(obj.find('bndbox/xmin').text))
        ymin = int(float(obj.find('bndbox/ymin').text))
        xmax = int(float(obj.find('bndbox/xmax').text))
        ymax = int(float(obj.find('bndbox/ymax').text))
        category = obj.find('name').text
        # 在图像上绘制边界框
        cv2.rectangle(img, (xmin, ymin), (xmax, ymax), (0, 255, 0), 2)

        # 在边界框上显示类别
        label = category
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.5
        font_thickness = 1
        label_size, _ = cv2.getTextSize(
            label, font, font_scale, font_thickness)
        label_x = xmin
        label_y = ymin + int((ymax - ymin)/2)
        img = cv2.putText(img, label, (label_x, label_y),
                          font, font_scale, (0, 255, 0), font_thickness)

    # 保存带有边界框的图像
    cv2.imwrite(output_img_file, img)
 

