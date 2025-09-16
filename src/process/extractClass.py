'''
根据输入的类别,将指定的img和xml提取到目标文件夹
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

class ExtractClass:
    def __init__(self, label_folder, img_folder, save_label_folder, save_img_folder):
        self.extract_class_ = ['truck', 'machine','crane']
        self.label_folder_ = label_folder
        self.img_folder_ = img_folder
        self.save_label_folder_ = save_label_folder
        self.save_img_folder_ = save_img_folder
        self.extract_folder_ = 'extract'  # 需要提取的文件夹名称
        # self.folders_list_ = ['dianli','gongdi','zengceng','yzc_images','yzc_video','ltgs','yzc_images_add','visDrone']
        # self.folders_list_ = ['gongdi']
        self.folders_list_ = ['dianli','zengceng','yzc_images','yzc_video','ltgs','yzc_images_add','visDrone']
        self.pool_size_ = 96
        self.labels_raw_ = 'labels_raw'
        self.images_raw_ = 'images_raw'


    def make_extract_data(self):
        for folder in self.folders_list_:
            make_dir(os.path.join(self.save_img_folder_, folder))
            make_dir(os.path.join(self.save_label_folder_, folder))
            label_final_folder = os.path.join(
                self.label_folder_, folder, self.labels_raw_)  
            img_final_folder = os.path.join(
                self.img_folder_, folder, self.images_raw_)
            img_final_save_folder = os.path.join(
                self.save_img_folder_, folder, self.extract_folder_)
            label_final_save_folder = os.path.join(
                self.save_label_folder_, folder, self.extract_folder_)
            make_dir(img_final_save_folder)
            make_dir(label_final_save_folder)

            pool = Pool(self.pool_size_)
            files = os.listdir(img_final_folder)
            pool.starmap(self.extract_process, [(img_final_folder, img_final_save_folder, label_final_folder,label_final_save_folder,file_name_with_extension) for file_name_with_extension in files])
            pool.close()
            pool.join()
    
    def extract_process(self,img_final_folder, img_final_save_folder, label_final_folder,label_final_save_folder,file_name_with_extension):
        print(file_name_with_extension)
        file_name = os.path.splitext(file_name_with_extension)[0]
        label_name_with_extension = file_name + '.xml'
        source_label_file = os.path.join(
            label_final_folder, label_name_with_extension)
        if (self.check_has_extract_class(source_label_file)):
            source_img_file = os.path.join(
                img_final_folder, file_name_with_extension)
            destination_img_file = os.path.join(
                img_final_save_folder, file_name_with_extension)
            destination_label_file = os.path.join(
                label_final_save_folder, label_name_with_extension)
            # 复制图片
            shutil.copyfile(source_img_file, destination_img_file)
            # 复制xml
            shutil.copyfile(source_label_file, destination_label_file)
            self.filter_xml_classes(destination_label_file)
        
    def check_has_extract_class(self, label_file):
        if os.path.exists(label_file):
            tree = ET.parse(label_file)
            root = tree.getroot()
            for obj in root.findall('object'):
                category = obj.find('name').text
                if (category in self.extract_class_):
                    return True
        return False


    def filter_xml_classes(self, xml_file):
        tree = ET.parse(xml_file)
        root = tree.getroot()
        objects = root.findall('object')
        for obj in objects:
            category = obj.find('name').text
            if category not in self.extract_class_:
                root.remove(obj)
        tree.write(xml_file)
    
    
img_folder = '/mnt/nfs_105/dataset_new/'
label_folder = '/mnt/nfs_105/dataset_new/handle_label/'

# 存储的label和img都是在原始数据上增加文件夹保存
save_img_folder = '/mnt/nfs_105/dataset/extract/'
save_label_folder = '/mnt/nfs_105/dataset/extract/handle_label/'
DAM = ExtractClass(label_folder, img_folder,
                    save_label_folder, save_img_folder)

DAM.make_extract_data()