
import os
import xml.etree.ElementTree as ET
import pandas as pd
import sys

sys.path.append('./src')

from tools.convertTools import *
from config.common import *
from buildData.buildFolder import label_path

cls_list = []
pic_w_list = []
pic_h_list = []
w_list = []
h_list = []
area_list = []
file_list = []

# for doc in os.listdir(label_path):
#     print(doc)
#     for file in os.listdir(os.path.join(label_path, doc)):
#         xml_path = os.path.join(label_path, doc, file)

#         in_file = open(xml_path, mode='r', encoding='utf-8')  # 读取xml文件路径
#         try:
#             tree = ET.parse(in_file)
#         except Exception as e:
#             print(f'parse error input xml path = {xml_path}')
#             continue

#         root = tree.getroot()
#         size = root.find('size')
#         pic_w = int(size.find('width').text)
#         pic_h = int(size.find('height').text)

#         for obj in root.iter('object'):
#             cls = obj.find('name').text
#             if cls not in classes:
#                 continue
#             cls_id = classes.index(cls) + 1
#             xml_box = obj.find('bndbox')
#             b = (float(xml_box.find('xmin').text), float(xml_box.find('xmax').text), float(xml_box.find('ymin').text), float(xml_box.find('ymax').text))
#             w = abs(float(xml_box.find('xmax').text) - float(xml_box.find('xmin').text))
#             h = abs(float(xml_box.find('ymin').text) - float(xml_box.find('ymax').text))

#             cls_list.append(cls)
#             pic_w_list.append(pic_w)
#             pic_h_list.append(pic_h)
#             w_list.append(w)
#             h_list.append(h)
#             area_list.append(cal_area(b))
#             file_list.append(file)

# res_data = pd.DataFrame({
#     'cls': cls_list,
#     'pic_w': pic_w_list,
#     'pic_h': pic_h_list,
#     'w': w_list,
#     'h': h_list,
#     'area': area_list,
#     'file': file_list
# })


# res_data.to_csv('./res_static.csv', index=False, header=True, sep=',')