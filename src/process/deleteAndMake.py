# 将label中的 head和helmet宽度或者高度小于10的删除  在每个label数据集里，保存在delete文件夹中
# 将safebelt和head数据的图片获取出来    在每个图片和label数据集里，保存在enhance文件夹中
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

class DeleteAndMake:
    def __init__(self, label_folder, img_folder, save_label_folder, save_img_folder):
        self.delete_class_ = ['head', 'helmet']
        self.enhance_class_ = ['head', 'helmet']
        # self.enhance_class_ = ['wire', 'nowire']
        # self.enhance_class_ = ['safebelt']
        self.label_folder_ = label_folder
        self.img_folder_ = img_folder
        self.save_label_folder_ = save_label_folder
        self.save_img_folder_ = save_img_folder
        self.delete_edge_ = 4  # 删除边界，超过delete_edge_的直接删除label里的数据
        self.delete_folder_ = 'labels_delete'  # 制作需要删除类别的文件夹名称
        self.enhance_folder_ = 'enhance'  # 制作需要图像增强的文件夹名称
        # self.folders_list_ = [f for f in os.listdir(
        #     self.label_folder_) if os.path.isdir(os.path.join(self.label_folder_, f))]
        # self.folders_list_ = ['soda','visDrone','fireSmoke','yzc_vague','yzc_sr','sheep','cow','highway','xn_vague']

        self.folders_list_ =['perDrone','dianli','gongdi','zengceng','yzc_images','yzc_video','ltgs','yzc_images_add','xn_video']
        self.pool_size_ = 96

    def get_label_suffix(self,folder):
        return 'labels_raw'
    
    def get_image_suffix(self,folder):
        return 'images_raw'

    def make_delete_data(self):
        for folder in self.folders_list_:
            file_suffix = self.get_label_suffix(folder)
            label_final_folder = os.path.join(
                self.label_folder_, folder, file_suffix)
            print(rf'delete folder {folder}')
            label_final_save_folder = os.path.join(
                self.save_label_folder_, folder, self.delete_folder_)
            if os.path.exists(label_final_save_folder):
                shutil.rmtree(label_final_save_folder)
            print(rf'make folder {folder}')
            make_dir(label_final_save_folder)
            
            
            pool = Pool(self.pool_size_)
            files = os.listdir(label_final_folder)
            pool.starmap(self.delete_process, [(label_final_folder,label_final_save_folder, file_name) for file_name in files])
            pool.close()
            pool.join()
                
    def delete_process(self,label_final_folder,label_final_save_folder, file_name):
        print(f"process file_name: {file_name}")
        label_file = os.path.join(label_final_folder, file_name)
        label_save_file = os.path.join(label_final_save_folder, file_name)
        self.process_boxes_from_label(label_file, label_save_file)
        

    def process_boxes_from_label(self, label_file, label_save_file):
        # 复制原始label文件
        shutil.copyfile(label_file, label_save_file)
        tree = ET.parse(label_save_file)
        root = tree.getroot()
        # 遍历label文件中的每个对象
        for obj in root.findall('object'):
            # 读取边界框坐标
            xmin = int(float(obj.find('bndbox/xmin').text))
            ymin = int(float(obj.find('bndbox/ymin').text))
            xmax = int(float(obj.find('bndbox/xmax').text))
            ymax = int(float(obj.find('bndbox/ymax').text))
            height_minus = ymax - ymin
            width_minus = xmax - xmin
            category = obj.find('name').text
            # if (category in self.delete_class_):
            #     if (max(height_minus,width_minus) <= self.delete_edge_):
            #         root.remove(obj)
            if (max(height_minus,width_minus) <= self.delete_edge_):
                root.remove(obj)
        tree.write(label_save_file)

    def make_enhance_data(self):
        for folder in self.folders_list_:
            image_suffix = self.get_image_suffix(folder)
            label_final_folder = os.path.join(
                self.label_folder_, folder, self.delete_folder_)  # label在delete文件夹里
            img_final_folder = os.path.join(
                self.img_folder_, folder, image_suffix)
            img_final_save_folder = os.path.join(
                self.save_img_folder_, folder, self.enhance_folder_)
            label_final_save_folder = os.path.join(
                self.save_label_folder_, folder, self.enhance_folder_)
            make_dir(img_final_save_folder)
            make_dir(label_final_save_folder)

            pool = Pool(self.pool_size_)
            files = os.listdir(img_final_folder)
            pool.starmap(self.enhance_process, [(img_final_folder, img_final_save_folder, label_final_folder,label_final_save_folder,file_name_with_extension) for file_name_with_extension in files])
            pool.close()
            pool.join()
    
    def enhance_process(self,img_final_folder, img_final_save_folder, label_final_folder,label_final_save_folder,file_name_with_extension):
        print(file_name_with_extension)
        file_name = os.path.splitext(file_name_with_extension)[0]
        label_name_with_extension = file_name + '.xml'
        source_label_file = os.path.join(
            label_final_folder, label_name_with_extension)
        if (self.check_has_enchance_class(source_label_file)):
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
        
    def check_has_enchance_class(self, label_file):
        if os.path.exists(label_file):
            tree = ET.parse(label_file)
            root = tree.getroot()
            for obj in root.findall('object'):
                category = obj.find('name').text
                if (category in self.enhance_class_):
                    return True
        return False


img_folder = '/workspace/liling/data/dataset'
label_folder = '/workspace/liling/data/dataset/handle_label/'

# 存储的label和img都是在原始数据上增加文件夹保存
save_img_folder = '/workspace/liling/data/dataset'
save_label_folder = '/workspace/data/liling/dataset/handle_label/'
DAM = DeleteAndMake(label_folder, img_folder,
                    save_label_folder, save_img_folder)
# DAM.make_delete_data()
DAM.make_enhance_data()
