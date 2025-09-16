# 对数据集中各个标签的长宽分布进行统计
import xml.etree.ElementTree as ET
import os
import matplotlib.pyplot as plt
import numpy as np
import sys
sys.path.append('./src')
from tools.fileTools import make_dir

class XmlDistribution:
    def __init__(self) -> None:
        self.class_ = ['gap', 'ground', 'head', 'helmet', 'offground', 'safebelt',
                       'vest', 'puddle', 'crane', 'tower crane', 'hook', 'machine',
                       'ship', 'slogan','fire','smoke','buoy','hole safety','hole unsafety','rebar',
                       'scar','wire','nowire','car','truck','bus','cow','sheep','cone','gantry',]
        self.human_class_ = ['ground', 'head', 'helmet', 'offground', 'safebelt',
                             'vest']
        self.type_class_ = ['soda','visDrone','perDrone','other','dianli','gongdi','fireSmoke','zengceng','yzc_images',
                 'yzc_vague','yzc_sr','yzc_video','ltgs','sheep','cow','highway']
        self.total_count_ = {}
        self.height_count_ = {}
        self.width_count_ = {}
        self.init_count_()

    def init_count_(self):
        for c in self.class_:
            self.total_count_[c] = 0
            self.height_count_[c] = []
            self.width_count_[c] = []

    def calculate_area_(self, xmin, ymin, xmax, ymax):
        return (float(xmax) - float(xmin)) * (float(ymax) - float(ymin))

    def parse_xml_(self, file_path):
        # 读取XML文件
        tree = ET.parse(file_path)
        root = tree.getroot()
        # 遍历每个object
        for obj in root.findall('object'):
            name = obj.find('name').text
            pose = obj.find('pose').text
            truncated = obj.find('truncated').text
            difficult = obj.find('difficult').text
            # 获取bounding box的坐标
            if name in self.class_:
                bndbox = obj.find('bndbox')
                xmin = bndbox.find('xmin').text
                ymin = bndbox.find('ymin').text
                xmax = bndbox.find('xmax').text
                ymax = bndbox.find('ymax').text
                # area = self.calculate_area_(xmin, ymin, xmax, ymax)
                height = float(ymax) - float(ymin)
                width = float(xmax) - float(xmin)
                self.height_count_[name].append(int(height))
                self.width_count_[name].append(int(width))
                self.total_count_[name] += 1
            else:
                print(f"Class {name} not found in CLASSES")

    # 递归遍历文件夹中的XML文件
    def parse_folder(self, folder_path, save_folder):
        #统计所有
        # save_folder = rf'./testDistribution/all/'
        # for folder in self.type_class_:
        #     folder_path = rf'/mnt/nfs_105/dataset_new/handle_label/{folder}/labels_raw/'
        #     for filename in os.listdir(folder_path):
        #         file_path = os.path.join(folder_path, filename)
        #         if os.path.isdir(file_path):
        #             self.parse_folder(file_path)  # 如果是文件夹，递归调用parse_folder
        #         elif filename.endswith('.xml'):
        #             self.parse_xml_(file_path)  # 如果是XML文件，调用parse_xml解析
        #统计各个类别
        for filename in os.listdir(folder_path):
            file_path = os.path.join(folder_path, filename)
            if os.path.isdir(file_path):
                self.parse_folder(file_path)  # 如果是文件夹，递归调用parse_folder
            elif filename.endswith('.xml'):
                self.parse_xml_(file_path)  # 如果是XML文件，调用parse_xml解析
        self.distri_plot_(save_folder)
        self.total_plot(save_folder)

    def total_plot(self, save_folder):
        print(self.total_count_)
        # 将数据转换为列表
        labels = list(self.total_count_.keys())
        values = list(self.total_count_.values())
        plt.figure()
        # 创建柱状图
        plt.bar(labels, values)
        plt.xticks(rotation=90, fontsize=8)  # 将标签旋转90
        # 添加标题
        plt.xlabel('class')
        plt.ylabel('count')
        for i, v in enumerate(values):
            plt.text(i, v + 0.1, str(v), ha='center')

        save_path = os.path.join(
            save_folder, f'total_distribution.png')
        plt.savefig(save_path)

    # 长宽分布统计

    def distri_plot_(self, save_folder):
        for name, data in self.height_count_.items():
            if (len(data) == 0):
                continue
            # data = [d for d in data if d<200]
            self.distri_item_plot_(data)
            save_path = os.path.join(
                save_folder, f'height_distribution_{name}.png')
            plt.savefig(save_path)

        for name, data in self.width_count_.items():
            if (len(data) == 0):
                continue
            self.distri_item_plot_(data)
            save_path = os.path.join(
                save_folder, f'width_distribution_{name}.png')
            plt.savefig(save_path)

    def distri_item_plot_(self, data):
        # 计算直方图数据
        plt.figure()
        hist_data, bin_edges = np.histogram(data, bins=20)
        # 绘制直方图
        plt.bar(bin_edges[:-1], hist_data,
                width=(bin_edges[1]-bin_edges[0]), edgecolor='black')
        for i in range(len(hist_data)):
            plt.annotate(str(hist_data[i]), xy=(
                bin_edges[i], hist_data[i]), ha='center', va='bottom')

name = 'yzc_vague'
# 遍历文件夹中的XML文件
folder_path = rf'/mnt/nfs_105/dataset_new/handle_label/{name}/labels_raw/'
save_folder = rf'./testDistribution/{name}/'
make_dir(save_folder)
xmlDistri = XmlDistribution()
xmlDistri.parse_folder(folder_path, save_folder)
