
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
import pandas as pd
from multiprocessing import Pool

'''
将有差异的数据转成xml进行人工处理，并存储已经处理过的数据名称，在之后数据迭代清洗时避免重复处理这些数据
'''



def is_inside(box1, box2):
    """
    判断box1是否完全在box2内部
    """
    x1_min, y1_min, x1_max, y1_max = box1
    x2_min, y2_min, x2_max, y2_max = box2
    return x2_min <= x1_min and y2_min <= y1_min and x1_max <= x2_max and y1_max <= y2_max

def is_intersect(box1, box2):
    """
    判断两个矩形框是否有交集
    """
    x1_min, y1_min, x1_max, y1_max = box1
    x2_min, y2_min, x2_max, y2_max = box2
    return not (x1_max < x2_min or x2_max < x1_min or y1_max < y2_min or y2_max < y1_min)

def merge_boxes(box1, box2):
    """
    合并两个有交集的矩形框为一个大的矩形框
    """
    x1_min, y1_min, x1_max, y1_max = box1
    x2_min, y2_min, x2_max, y2_max = box2
    return [min(x1_min, x2_min), min(y1_min, y2_min), max(x1_max, x2_max), max(y1_max, y2_max)]


def deduplicate_and_merge_boxes(box_list,extend_pixels=20):
    """
    对给定的矩形框列表进行去重（去除完全被包含的框体）以及合并有交集的框体操作
    :param box_list: 矩形框列表，每个矩形框格式为 [xmin, ymin, xmax, ymax]
    :return: 处理后的矩形框列表
    """

    result_box_list = []
    while box_list:
        box = box_list.pop(0)
        should_remove = []
        for idx, other_box in enumerate(box_list):
            if is_inside(box, other_box):
                # 当前box完全被other_box包含，标记当前box要移除
                break
            elif is_inside(other_box, box):
                # other_box完全被当前box包含，标记other_box要移除
                should_remove.append(idx)
            elif is_intersect(box, other_box):
                # 有交集，合并两个框体
                box = merge_boxes(box, other_box)
                should_remove.append(idx)
        else:
            result_box_list.append(box)
        # 从后往前删除要移除的元素，避免索引变化问题
        for index in sorted(should_remove, reverse=True):
            del box_list[index]
    extended_result_box_list = []
    for box in result_box_list:
        xmin, ymin, xmax, ymax = box
        xmin = max(0, xmin - extend_pixels)
        ymin = max(0, ymin - extend_pixels)
        xmax = xmax + extend_pixels
        ymax = ymax + extend_pixels
        extended_result_box_list.append([xmin, ymin, xmax, ymax])
    return extended_result_box_list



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

def make_element(ET,root,label,box):
    object_elem = ET.SubElement(root, "object")
    ET.SubElement(object_elem, "name").text =str(label)
    bndbox = ET.SubElement(object_elem, "bndbox")
    ET.SubElement(bndbox, "xmin").text = str(box[0])
    ET.SubElement(bndbox, "ymin").text = str(box[1])
    ET.SubElement(bndbox, "xmax").text = str(box[2])
    ET.SubElement(bndbox, "ymax").text = str(box[3])
    




def get_res_compare(select_box_list, res_compare_list,ignore=None,focus=None):
    for res_compare in res_compare_list:
        if ignore:
            if res_compare.pre_label in ignore or res_compare.gt_label in ignore: continue   
        if focus:
            if res_compare.pre_label in focus or res_compare.gt_label in focus: 
                if(res_compare.pre_box):
                    select_box_list.append(res_compare.pre_box)
                if(res_compare.gt_box):
                    select_box_list.append(res_compare.gt_box)
        else:
            if(res_compare.pre_box):
                select_box_list.append(res_compare.pre_box)

def create_xml_from_rescompares(diff_info: DiffInfo, input_file: str, output_file: str, ignore: List=None, focus: List=None,xml_lists=None):
    xml_name = diff_info.xml_name
    print(rf'process {xml_name}')
    if len(diff_info.gt_failed)==0 and len(diff_info.pre_failed)==0:
        return
    
    select_box_list = []
    
    get_res_compare(select_box_list, diff_info.gt_failed,ignore=ignore,focus=focus)
    get_res_compare(select_box_list, diff_info.pre_failed,ignore=ignore,focus=focus)
     
    # print(select_box_list)  
    new_box_list = deduplicate_and_merge_boxes(select_box_list)     
    # print(new_box_list)      
       
                
    if len(new_box_list)==0: return
    
    # 复制原始XML文件到新路径
    shutil.copyfile(input_file, output_file)
    
    # 解析新复制的XML文件
    tree = ET.parse(output_file)
    root = tree.getroot()

    for box in new_box_list: 
        make_element(ET,root,'revise',box)  



    # 保存修改后的XML文件
    tree.write(output_file)
    
    


# def save_xml_name_to_excel(xml_name, key, excel_file='data.xlsx'):
#     """
#     将xml_name保存到指定Excel文件的对应sheet中，如果文件不存在则新建，存在则追加
#     :param xml_name: 要保存的xml_name字符串
#     :param key: 区分sheet的键值
#     :param excel_file: Excel文件名，默认为'data.xlsx'
#     """
#     try:
#         # 尝试读取已存在的Excel文件
#         df_exist = pd.read_excel(excel_file, sheet_name=None)
#         if key in df_exist:
#             # 如果指定的sheet存在，获取该sheet对应的DataFrame并追加新数据
#             df_sheet = df_exist[key]
#             if xml_name not in df_sheet['xml_name'].values:
#                 new_data = pd.DataFrame({'xml_name': [xml_name]})
#                 df_sheet = pd.concat([df_sheet, new_data], ignore_index=True)
#             else:
#                 print(f"{xml_name} already exists in the sheet, skipping...")
#         else:
#             # 如果指定的sheet不存在，创建一个新的DataFrame并添加xml_name
#             df_sheet = pd.DataFrame({'xml_name': [xml_name]})
#         # 将更新或新建的DataFrame保存回原Excel文件的对应sheet中
#         with pd.ExcelWriter(excel_file, mode='a', engine='openpyxl', if_sheet_exists='replace') as writer:
#             df_sheet.to_excel(writer, sheet_name=key, index=False)
#     except FileNotFoundError:
#         # 如果文件不存在，直接创建新的Excel文件和对应的sheet并保存xml_name
#         df_sheet = pd.DataFrame({'xml_name': [xml_name]})
#         df_sheet.to_excel(excel_file, sheet_name=key, index=False)


def save_xml_names_to_excel(xml_names, key, excel_file='data.xlsx'):
    """
    将xml_names列表中的所有名称保存到指定Excel文件的对应sheet中，如果文件不存在则新建，存在则追加
    :param xml_names: 要保存的包含xml_name字符串的列表
    :param key: 区分sheet的键值
    :param excel_file: Excel文件名，默认为'data.xlsx'
    """
    try:
        # 尝试读取已存在的Excel文件
        df_exist = pd.read_excel(excel_file, sheet_name=None)
        if key in df_exist:
            # 如果指定的sheet存在，获取该sheet对应的DataFrame
            df_sheet = df_exist[key]
            new_data = []
            for xml_name in xml_names:
                if xml_name not in df_sheet['xml_name'].values:
                    new_data.append(xml_name)
            if new_data:
                # 仅当有新数据时构建新的DataFrame并合并
                new_df = pd.DataFrame({'xml_name': new_data})
                df_sheet = pd.concat([df_sheet, new_df], ignore_index=True)
            else:
                print(f"All xml names already exist in the sheet, skipping...")
        else:
            # 如果指定的sheet不存在，创建一个新的DataFrame
            df_sheet = pd.DataFrame({'xml_name': xml_names})
        # 将更新或新建的DataFrame保存回原Excel文件的对应sheet中
        with pd.ExcelWriter(excel_file, mode='a', engine='openpyxl', if_sheet_exists='replace') as writer:
            df_sheet.to_excel(writer, sheet_name=key, index=False)
    except FileNotFoundError:
        # 如果文件不存在，直接创建新的Excel文件和对应的sheet并保存xml_names
        df_sheet = pd.DataFrame({'xml_name': xml_names})
        df_sheet.to_excel(excel_file, sheet_name=key, index=False)

    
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
                 'yzc_vague','yzc_sr','yzc_video_crop','yzc_video','ltgs','sheep','cow','highway']
    key = 'dianli'
    input_path = rf'/mnt/nfs_105/dataset_new/handle_label/{key}/labels_raw/'
    output_path = rf'/mnt/nfs_105/dataset/labels_revise/{key}/'
    create_folder(output_path)
    output_path = os.path.join(output_path,'images_raw')
    create_folder(output_path)
    data_pack = data_dict[rf'{key}_iter_diff_revise']
    process_statistic_path = './src/dataClean/file/statistic.xlsx'
    # focus_class = ['offground','hook','puddle','tower crane','gap','ship','crane','slogan','machine','vest','helmet']  #visDrone
    # focus_class = ['helmet','tower_crane','safebelt','vest','ground','offground','hook','crane','head',
    #                'car','truck','ship','nowire','machine','gap','slogan','fire','wire',
    #                'smoke','hole_unsafety','scar']  #gongdi
    # focus_class = ['helmet','tower_crane','safebelt','vest','ground','offground','hook','crane','head',
    #                'car','truck','ship','nowire','machine','slogan','fire','wire',
    #                'smoke','hole_unsafety','hole_safety','scar','rebar']   #yzc_images
    # focus_class = ['helmet','safebelt','vest','ground','offground','hook','crane','head',
    #                'car','truck','ship','machine','slogan','cone',
    #                'hole_unsafety','gap']   #yzc_video
    
    focus_class = ['helmet','safebelt','vest','ground','offground','hook','crane','head',
                   'car','truck','ship','nowire','machine','slogan','fire','wire',
                   'smoke','hole_unsafety','hole_safety','rebar','gap','buoy','ship','bus']  

    pool_size = 96
    pool = Pool(pool_size)
    pool.starmap(create_xml_from_rescompares, [(item, 
                                    os.path.join(input_path,item.xml_name),
                                    os.path.join(output_path,item.xml_name),
                                    None,
                                    focus_class,
                                    ) for item in data_pack])
    pool.close()
    pool.join()
    xml_names = os.listdir(output_path)
    save_xml_names_to_excel(xml_names,key,process_statistic_path)
    # python ./src/dataClean/make_compare_xml_second.py
    