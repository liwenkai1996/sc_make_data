'''
广角数据集处理
宽只保留中间为基础的2560尺寸图片,高只保留从下方为起始的三分之二，
边界保留标签逻辑：与原始的标签的box做iou，只保留大于阈值threshold的box，暂定threshold为0.3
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
import numpy as np

class WideDataPorcess:
    def __init__(self, label_folder, image_folder, save_label_folder, save_image_folder):
            self.threshold_ = 0.3
            self.label_folder_ = label_folder
            self.image_folder_ = image_folder
            self.save_label_folder_ = save_label_folder
            self.save_image_folder_ = save_image_folder
            self.image_suffix_ = 'images_raw'
            self.label_suffix_ = 'labels_raw'
            self.input_folder_ = 'yzc_video'
            self.output_folder_ = 'yzc_video_crop'
            self.pool_size_ = 20
            self.save_width_ = 2560
            self.save_high_ratio_ = 2/3

    def start(self):
        label_input_folder = os.path.join(
            self.label_folder_, self.input_folder_, self.label_suffix_)
        
        image_input_folder = os.path.join(
            self.image_folder_, self.input_folder_, self.image_suffix_)
        
        
        print(rf'delete folder {self.output_folder_}')
        label_output_folder = os.path.join(
            self.save_label_folder_, self.output_folder_, self.label_suffix_)
        if os.path.exists(label_output_folder):
            shutil.rmtree(label_output_folder)
        
        image_output_folder = os.path.join(
            self.save_image_folder_, self.output_folder_, self.image_suffix_)
        if os.path.exists(image_output_folder):
            shutil.rmtree(image_output_folder)
        
        print(rf'make folder {self.output_folder_}')
        make_dir(label_output_folder)
        make_dir(image_output_folder)
        
        # 调试
        # for file_name in os.listdir(image_input_folder):
        #     self.data_process(label_input_folder,label_output_folder, image_input_folder, image_output_folder, file_name)

        #实际运行
        pool = Pool(self.pool_size_)
        files = os.listdir(image_input_folder)
        pool.starmap(self.data_process, [(label_input_folder,label_output_folder, image_input_folder, image_output_folder, file_name) for file_name in files])
        pool.close()
        pool.join()
    
    def data_process(self,label_input_folder,label_output_folder, image_input_folder, image_output_folder, file_name):
        print(f"process file_name: {file_name}")
        file_id =  '.'.join(file_name.split('.')[:-1])
        label_name = file_id + '.xml'
        label_input_file = os.path.join(label_input_folder, label_name)
        label_output_file = os.path.join(label_output_folder, label_name)
        image_input_file = os.path.join(image_input_folder, file_name)
        image_output_file = os.path.join(image_output_folder, file_name)
        
        image = cv2.imread(image_input_file)
        h ,w = image.shape[0], image.shape[1]
        # 处理图片尺寸

        if w<self.save_width_ or not os.path.exists(label_input_file):
            return
            
        new_w = self.save_width_
        new_h = int(self.save_high_ratio_ * h)
        start_y = h - new_h
        center_x = w // 2
        start_x = center_x - new_w // 2

        image = image[start_y:start_y + new_h, start_x:start_x + new_w]

   
        
        #先复制一份
        shutil.copyfile(label_input_file, label_output_file)
        tree = ET.parse(label_output_file)
        root = tree.getroot()
        objects_to_keep = []

        for obj in root.findall('object'):
            bbox = obj.find('bndbox')
            xmin = int(float(bbox.find('xmin').text))
            ymin = int(float(bbox.find('ymin').text))
            xmax = int(float(bbox.find('xmax').text))
            ymax = int(float(bbox.find('ymax').text))

            box = np.array([xmin, ymin, xmax, ymax])
            iou = self.calculate_iou(np.array([start_x, start_y, start_x+new_w, start_y + new_h]), box, real_iou=False)

            if iou > self.threshold_:
                # 修正边界框坐标，使其对应到截取后的图像区域内
                xmin_adj = max(xmin, start_x) - start_x
                ymin_adj = max(ymin, start_y) - start_y
                xmax_adj = min(xmax, start_x + new_w) - start_x
                ymax_adj = min(ymax, start_y + new_h) - start_y

                if xmin_adj < xmax_adj and ymin_adj < ymax_adj:
                    obj.find('bndbox').find('xmin').text = str(xmin_adj)
                    obj.find('bndbox').find('ymin').text = str(ymin_adj)
                    obj.find('bndbox').find('xmax').text = str(xmax_adj)
                    obj.find('bndbox').find('ymax').text = str(ymax_adj)

                    objects_to_keep.append(obj)

       # 删除原始根节点下的所有object节点
        for obj in root.findall('object'):
            root.remove(obj)

        # 将保留的object节点添加到新根节点
        for obj in objects_to_keep:
            root.append(obj)

        tree.write(label_output_file)

        # 保存处理后的图片
        cv2.imwrite(image_output_file, image)

    def calculate_iou(self, box1, box2,real_iou=True):
        """
        计算两个矩形框的交并比（IoU）
        """
        x11, y11, x12, y12 = box1
        x21, y21, x22, y22 = box2

        xA = max(x11, x21)
        yA = max(y11, y21)
        xB = min(x12, x22)
        yB = min(y12, y22)

        inter_area = max(0, xB - xA + 1) * max(0, yB - yA + 1)

        box1_area = (x12 - x11 + 1) * (y12 - y11 + 1)
        box2_area = (x22 - x21 + 1) * (y22 - y21 + 1)
        if real_iou:
            iou = inter_area / (box1_area + box2_area - inter_area)
        else:
            iou = inter_area / box2_area

        return iou
        
        
        
        
if __name__ == '__main__':
    image_folder = '/mnt/nfs_105/dataset_new/'
    label_folder = '/mnt/nfs_105/dataset_new/handle_label/'
    save_image_folder = '/mnt/nfs_105/dataset_new/'
    save_label_folder = '/mnt/nfs_105/dataset_new/handle_label/'
    
    WDP = WideDataPorcess(label_folder, image_folder, save_label_folder, save_image_folder)
    WDP.start()
    