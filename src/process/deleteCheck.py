# 根据分布字典确定的区间分布，确定哪些小目标是可以删除的，并制作删除的xml文件
import os
import xml.etree.ElementTree as ET
from copy import deepcopy
import pickle
import shutil
import matplotlib.pyplot as plt
import random
import cv2
import sys
sys.path.append('./src')
from tools.imgTools import draw_boxes_from_xml

class DeleteCheck:
    def __init__(self, dict_folder, label_folder, img_folder, save_folder):
        self.class_ = {'gap', 'ground', 'head', 'helmet', 'offground', 'safebelt',
                       'vest', 'puddle', 'crane', 'tower crane', 'hook', 'machine',
                       'ship', 'slogan'}
        self.hunman_class_ = {'head', 'helmet',
                              'offground', 'ground'}  # 需要处理的类别
        self.dict_folder_ = dict_folder
        self.label_folder_ = label_folder
        self.img_folder_ = img_folder
        self.save_folder_ = save_folder
        self.check_len_ = 20  # 从数据中寻找的数据上限值

    def get_suffix(self):
        file_suffix = "raw"
        return file_suffix

    def get_dict(self, type, index):
        self.folders_list_ = [f for f in os.listdir(
            self.label_folder_) if os.path.isdir(os.path.join(self.label_folder_, f))]
        for folder in self.folders_list_:
            save_img_folder = os.path.join(
                self.save_folder_, folder)  # 根据每个类别做文件夹
            if not os.path.exists(save_img_folder):
                os.mkdir(save_img_folder)
            if (folder != type):
                continue
            height_save_folder_path = os.path.join(
                self.dict_folder_, folder, "height.pkl")
            width_save_folder_path = os.path.join(
                self.dict_folder_, folder, "width.pkl")
            with open(height_save_folder_path, 'rb') as file:
                loaded_height_dict = pickle.load(file)
            with open(width_save_folder_path, 'rb') as file:
                loaded_width_dict = pickle.load(file)
            self.get_picture(
                folder, loaded_width_dict, index)  # 只需判断宽即可

    def get_picture(self, folder, load_dict, index):
        file_suffix = self.get_suffix()
        label_final_folder = os.path.join(
            self.label_folder_, folder, file_suffix)
        img_final_folder = os.path.join(self.img_folder_, folder, file_suffix)

        for class_name in self.hunman_class_:
            save_img_final_folder = os.path.join(
                self.save_folder_, folder, class_name)

            if not os.path.exists(save_img_final_folder):
                os.mkdir(save_img_final_folder)

            dict_item_data = load_dict[class_name]
            if (not dict_item_data['divide']):
                continue
            parts_size = dict_item_data['parts_size']  # 每个区间的步长
            left_edge = parts_size*index
            right_edge = parts_size*(index+1)
            key = str(left_edge) + "-" + str(right_edge)
            save_img_final_index_folder = os.path.join(
                save_img_final_folder, key)
            if not os.path.exists(save_img_final_index_folder):  # 按区间存储数据
                os.mkdir(save_img_final_index_folder)
            final_data = []
            print(class_name, key)
            if (len(dict_item_data[key]) < self.check_len_):  # 小于len就把所有的都取出来
                final_data = deepcopy(dict_item_data[key])
            else:  # 否则就随机取len个数据
                final_data = random.sample(
                    dict_item_data[key], self.check_len_)
            for file_name_with_extension in os.listdir(img_final_folder):
                file_name = os.path.splitext(file_name_with_extension)[0]
                if (file_name in final_data):
                    img_file = os.path.join(
                        img_final_folder, file_name_with_extension)
                    label_file = os.path.join(
                        label_final_folder, file_name+'.xml')
                    save_file = os.path.join(
                        save_img_final_index_folder, file_name_with_extension)
                    draw_boxes_from_xml(
                        class_name, label_file, img_file, save_file, left_edge, right_edge)

    


dict_folder = '/opt/users/lwk/sc_submit_handle/distriDict/'
label_folder = '/mnt/nfs_105/dataset/handle_label/'
img_folder = '/mnt/nfs_105/dataset/'
save_folder = '/opt/users/lwk/sc_submit_handle/deleteCheck/'

DC = DeleteCheck(dict_folder, label_folder, img_folder, save_folder)
type = 'soda'  # 数据集类别
index = 1  # 获取的数据集第几个区间的索引
DC.get_dict(type, index)
