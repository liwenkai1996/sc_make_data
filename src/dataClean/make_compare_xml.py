
from dataclasses import dataclass, field
import pickle
from tools import *
from typing import NamedTuple, List
import pickle
import xml.etree.ElementTree as ET
import xml.dom.minidom
import cv2
import os
import shutil


def prettify(elem):
    """返回一个漂亮打印的XML字符串用于元素."""
    rough_string = ET.tostring(elem, 'utf-8')
    reparsed = xml.dom.minidom.parseString(rough_string)
    return reparsed.toprettyxml(indent="  ")

def check_object_elem(root):
    for child in root:
        if child.tag == "object":
            return True
    return False

def create_folder(output_path):
    if os.path.exists(output_path):
        # 如果文件夹存在，先删除它
        shutil.rmtree(output_path)
        print(f"{output_path} 文件夹已存在，已删除。")

    # 然后重新创建文件夹
    os.mkdir(output_path)
    print(f"{output_path} 文件夹创建成功。")

def make_element(ET,root,label,box,suffix):
    object_elem = ET.SubElement(root, "object")
    ET.SubElement(object_elem, "name").text =str(label) + suffix
    bndbox = ET.SubElement(object_elem, "bndbox")
    ET.SubElement(bndbox, "xmin").text = str(box[0])
    ET.SubElement(bndbox, "ymin").text = str(box[1])
    ET.SubElement(bndbox, "xmax").text = str(box[2])
    ET.SubElement(bndbox, "ymax").text = str(box[3])
    

def create_xml_from_rescompares(diff_info: DiffInfo, root_path: str, output_file: str, ignore: List=None, focus: List=None):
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
    if len(diff_info.gt_failed)==0 and len(diff_info.pre_failed)==0:
        return
    for res_compare in diff_info.gt_failed:
        if ignore:
            if res_compare.pre_label in ignore: continue   
        if focus:
            if res_compare.pre_label in focus: 
                make_element(ET,root,res_compare.pre_label,res_compare.pre_box,"_pre")
                make_element(ET,root,res_compare.gt_label,res_compare.gt_box,"_gt")   #适配现在的结构
        else:
            make_element(ET,root,res_compare.pre_label,res_compare.pre_box,"_pre")
            
            
            
    for res_compare in diff_info.pre_failed:
        if ignore:
            if res_compare.gt_label in ignore: continue
        if focus:
            if res_compare.gt_label in focus: 
                make_element(ET,root,res_compare.gt_label,res_compare.gt_box,"_gt")
        else:
            make_element(ET,root,res_compare.gt_label,res_compare.gt_box,"_gt")
    if not check_object_elem(root): return
    # 生成美化后的XML字符串
    formatted_xml = prettify(root)
    # 写入到文件
    with open(output_file, 'w') as f:
        f.write(formatted_xml)

    # # 将构建的XML树写入文件
    # tree = ET.ElementTree(root)
    # tree = prettify(tree)
    # tree.write(output_file)
    
def load_data_dict(path):
    data_dict = {}
    for file_id, file_name, file_path in iter_file_id(path):
        if file_name.endswith('res'):
            with open(file_path, 'rb') as f:
                pickle_data = pickle.load(f)
                data_dict[file_id] = pickle_data
    return data_dict    
    
@dataclass
class DiffInfo:
    img_name: str
    xml_name: str
    compare_pass: int = 0
    compare_failed: int = 0
    gt_failed: List[ResCompare] = field(default_factory=list)
    pre_failed: List[ResCompare] = field(default_factory=list)

if __name__ == "__main__":
    data_dict = load_data_dict(r'/home/work/liwenkai/sc_make_data/src/datasets_tools/diff_res')
    key_list = ['soda','visDrone','perDrone','other','dianli','gongdi','fireSmoke','zengceng','yzc_images',
                 'yzc_vague','yzc_sr','yzc_video_crop','ltgs','sheep','cow','highway']
    key = 'yzc_video_crop'
    input_path = rf'/mnt/nfs_105/dataset_new/{key}/images_raw'
    output_path = rf'/mnt/nfs_105/dataset/labels_revise/{key}/'
    create_folder(output_path)
    output_path = os.path.join(output_path,'images_raw')
    create_folder(output_path)
    data_pack = data_dict[rf'{key}_iter_diff']
    for item in data_pack:
        xml_name = item.xml_name
        print(rf'process {xml_name}')
        create_xml_from_rescompares(item, 
                                    input_path,
                                    os.path.join(output_path,xml_name),
                                    None,
                                    ['car','crane','machine','truck','bus','ground','offground','vest','head','helmet','safebelt'])