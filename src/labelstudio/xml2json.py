'''
将voc的数据格式变成label-studio工具需要的数据格式,xml变成json
'''

import xml.etree.ElementTree as ET
import json
import os
import re
import cv2
# image": "/data/local-files/?d=soda/static/35/hpdji46.jpg
import sys
sys.path.append('./src')
from tools.fileTools import make_dir,get_folder_list
class BuildLabelData:
    def __init__(self, label_folder):
        self.label_folder_ = label_folder
        # self.label_sou_suffix_ = 'raw'
        # self.img_sou_fuffix_ = 'extract'
        self.label_sou_suffix_ = 'xml'
        self.img_sou_fuffix_ = 'images'
        self.des_suffix_ = 'rotation_json'
        
        self.need_flag_ = False  #是否开启所需要类别过滤
        # self.need_class_ = ['head','helmet','ground','offground','vest','safebelt','car']
        self.sou_folder_ = os.path.join(self.label_folder_,self.label_sou_suffix_)
        self.des_folder_ = os.path.join(self.label_folder_,self.des_suffix_)
        self.adress_suffix_ = "/data/local-files/?d="   #制作json的地址图片地址前缀
        # self.match_ = r"/dataset_new/(.*)/"  #正则匹配项以适配图片地址
        self.match_ = r"/dataset/(.*)/"  #正则匹配项以适配图片地址
        
    def start(self,img_folder):
        make_dir(self.des_folder_)
        self.folders_list_ = get_folder_list(self.sou_folder_)
        if(len(self.folders_list_)==0):
            make_dir(self.des_folder_)
            for xml_file in os.listdir(self.sou_folder_):
                print(rf'process {xml_file}')
                self.img_folder_ = os.path.join(img_folder, self.img_sou_fuffix_)
                try:
                    address, height, width = self.make_adress(xml_file)
                    xml_path = os.path.join(self.sou_folder_, xml_file)
                    self.xml_to_json(self.des_folder_,xml_path, address, height, width)
                except Exception as e:
                    print(f"错误: 没有匹配图片: {e}")
        else:
            for folder in self.folders_list_:
                print(folder)
                des_json_folder = os.path.join(self.des_folder_,folder)
                make_dir(des_json_folder)
                for xml_file in os.listdir(os.path.join(self.sou_folder_, folder)):
                    self.img_folder_ = os.path.join(img_folder, self.img_sou_fuffix_)
                    address, height, width = self.make_adress(xml_file)
                    xml_path = os.path.join(self.sou_folder_, folder, xml_file)
                    self.xml_to_json(des_json_folder,xml_path, address, height, width)

    def make_adress(self,xml_file):
        for img_file in os.listdir(self.img_folder_):
            file_name = os.path.splitext(img_file)[0]
            xml_name = os.path.splitext(xml_file)[0]
            if(file_name == xml_name):
                img_path = os.path.join(self.img_folder_ , img_file)
                # 读取图像
                img = cv2.imread(img_path)
                height, width, channel = img.shape
                match = re.search(self.match_, img_path)
                if match:
                    extracted_string = match.group(1)
                    return self.adress_suffix_ + extracted_string + '/' + img_file, height, width 
                
        
        
    def xml_to_json(self,des_json_folder, xml_path,address, height, width):
        tree = ET.parse(xml_path)
        root = tree.getroot()

        json_data = {
            "data": {
                "image": address
            }
        }
        predictions = [{
            "model_version": "one",
            "score": 0.5
        }]
        result = []

        for ind,obj in enumerate(root.findall('object')):
            category = obj.find('name').text
            if(self.need_flag_):  
                if category not in self.need_class_:
                    continue
                
            rotation = 0
            rotation_elem = obj.find('rotation')
            if rotation_elem is not None and rotation_elem.text:
                rotation = float(rotation_elem.text)
            xmin = float(obj.find('bndbox').find('xmin').text)
            ymin = float(obj.find('bndbox').find('ymin').text)
            xmax = float(obj.find('bndbox').find('xmax').text)
            ymax = float(obj.find('bndbox').find('ymax').text)
            
            
            result_x = round(xmin * 100 / width,5)
            result_y = round(ymin  * 100 / height,5)
            result_width = round((xmax - xmin) * 100 / width,5)
            result_height = round((ymax - ymin) * 100 / height,5)
            
            
            result_item = {
                "id": "result"+str(ind),
                "type": "rectanglelabels",
                "from_name": "label",
                "to_name": "image",
                "original_width": width,
                "original_height": height,
                "image_rotation": 0,
                "value": {
                    "rotation": rotation,
                    "x": result_x,
                    "y": result_y,
                    "width": result_width,
                    "height": result_height,
                    "rectanglelabels": [category]
                }
            }
            result.append(result_item)

        predictions[0]["result"] = result
        json_data["predictions"] = predictions
        file_name = os.path.splitext(xml_path.split('/')[-1])[0] + '.json'
        json_file = des_json_folder+'/'+file_name
        with open(json_file, 'w') as f:
            json.dump(json_data, f, indent=4)
            
# folder_list = ['dianli','gongdi','soda','other','background','visDrone','zengceng','yzc']

key = 'gongdi'
# label_folder = rf'/mnt/nfs_105/dataset/labels_revise/{key}/'
# img_folder = rf'/mnt/nfs_105/dataset_new/{key}/'
# label_folder = '/mnt/nfs_105/dataset/abnormal_data_extract/20250328/handle_label/'
# img_folder = '/mnt/nfs_105/dataset/abnormal_data_extract/20250328/need_label_data/'


# img_folder = rf'/mnt/nfs_105/dataset/old_data/sanyun_process/{key}/'
# label_folder = rf'/mnt/nfs_105/dataset/old_data/sanyun_process/sanyun_revise/{key}/'


# img_folder = rf'/mnt/nfs_105/dataset/show_images/20250430/'
# label_folder = rf'/mnt/nfs_105/dataset/show_images/20250430/'
# img_folder = rf'/mnt/nfs_105/dataset/yx/20250728/'
# label_folder = rf'/mnt/nfs_105/dataset/yx/20250728/'

img_folder = rf'/mnt/nfs_105/dataset/yx/20250729/yzc_zoom_video_20250627/'
label_folder = rf'/mnt/nfs_105/dataset/yx/20250729/yzc_zoom_video_20250627/'

# key = 'first_caiji_output'
# key = 'second_caiji_output'
# key = 'third_caiji_output'
# key = 'yzc_caiji_output'
# key = 'yzc_caiji_images'
# key = 'first_caiji_images'
# img_folder = rf'/mnt/nfs_105/dataset/add_data/{key}'
# label_folder = rf'/mnt/nfs_105/dataset/add_data/handle_label/{key}/'

BLD = BuildLabelData(label_folder)
BLD.start(img_folder)
# python ./src/labelstudio/xml2json.py
