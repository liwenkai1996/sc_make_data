# 根据xmlDistribution.py生成的分布图，确定每个类型的分布区间，将分布区间细分为若干个子分布区间，并统计每个子区间内的包含图片的图片名称
from buildDistriDictConfig import distriDictConfig
import os
import xml.etree.ElementTree as ET
from copy import deepcopy
import pickle
import shutil
import matplotlib.pyplot as plt


class BuildDistriDict:
    def __init__(self, label_folder, img_folder, save_folder):
        self.class_ = {'gap', 'ground', 'head', 'helmet', 'offground', 'safebelt',
                       'vest', 'puddle', 'crane', 'tower crane', 'hook', 'machine',
                       'ship', 'slogan'}
        self.equal_parts_ = 10  # 第一部分区间等分数量
        self.label_folder_ = label_folder
        self.img_folder_ = img_folder
        self.save_folder_ = save_folder
        self.folders_list_ = self.create_folders()
        # 字典中的字段
        self.divide_ = "divide"  # 是否产生区间
        self.parts_size_ = "parts_size"  # 每个区间的步长
        self.fir_num_ = "fir_num"  # 划分区间的边界
        self.sec_num_ = "sec_num"  # 异常值的边界
        self.total_ = "total"  # 不划分区间时存储数据的字段
        self.abnormal_ = "abnormal"  # 异常数据存储的字段

    def create_folders(self):
        folders_list = [f for f in os.listdir(
            self.label_folder_) if os.path.isdir(os.path.join(self.label_folder_, f))]
        for folder in folders_list:
            new_folder_path = os.path.join(self.save_folder_, folder)
            if not os.path.exists(new_folder_path):
                os.mkdir(new_folder_path)
        return folders_list

    def get_suffix(self):
        file_suffix = "raw"
        return file_suffix

    def build_dict(self, type):
        for folder in self.folders_list_:
            if (folder != type):
                continue
            item_dict = self.parse_config(distriDictConfig[folder])
            file_suffix = self.get_suffix()
            file_folder = os.path.join(self.label_folder_, folder, file_suffix)
            height_item_dict, width_item_dict = self.get_dict_data(
                file_folder, item_dict)

            height_save_folder_path = os.path.join(
                self.save_folder_, folder, "height.pkl")
            width_save_folder_path = os.path.join(
                self.save_folder_, folder, "width.pkl")

            with open(height_save_folder_path, 'wb') as file:
                pickle.dump(height_item_dict, file)
            with open(width_save_folder_path, 'wb') as file:
                pickle.dump(width_item_dict, file)

    def parse_config(self, config):
        item_dict = {}
        for c in self.class_:
            class_dict = {}
            if (config[c] == self.total_ or config[c] == "none"):
                class_dict[self.total_] = []
                class_dict[self.divide_] = False
            else:
                fir_num, sec_num = config[c].split(',')
                fir_num, sec_num = int(fir_num), int(sec_num)
                parts_size = fir_num//self.equal_parts_
                for i in range(self.equal_parts_):
                    key_name = str(i * parts_size) + "-" + \
                        str((i+1) * parts_size)
                    class_dict[key_name] = []
                    class_dict[self.parts_size_] = parts_size
                class_dict[str(fir_num) + "-" + str(sec_num)] = []
                class_dict[self.total_] = []
                class_dict[self.fir_num_] = fir_num
                class_dict[self.sec_num_] = sec_num
                class_dict[self.divide_] = True
            item_dict[c] = class_dict
        return item_dict

    def get_dict_data(self, file_folder, item_dict):
        height_item_dict, width_item_dict = deepcopy(
            item_dict), deepcopy(item_dict)  # 同时给宽高拷贝一份初始化字典
        self.parse_folder(file_folder, height_item_dict, width_item_dict)
        return height_item_dict, width_item_dict

    def parse_folder(self, file_folder, height_item_dict, width_item_dict):
        for filename in os.listdir(file_folder):
            print(filename)
            file_path = os.path.join(file_folder, filename)
            if os.path.isdir(file_path):
                # 如果是文件夹，递归调用parse_folder
                self.parse_folder(
                    file_path,  height_item_dict, width_item_dict)
            elif filename.endswith('.xml'):
                self.parse_xml_(file_path,  height_item_dict,
                                width_item_dict)  # 如果是XML文件，调用parse_xml解析

    def parse_xml_(self, file_path,  height_item_dict, width_item_dict):

        # 读取XML文件
        file_name = os.path.splitext(os.path.basename(file_path))[0]
        tree = ET.parse(file_path)
        root = tree.getroot()
        # 遍历每个object
        for obj in root.findall('object'):
            class_name = obj.find('name').text
            # 获取bounding box的坐标
            if class_name in self.class_:
                bndbox = obj.find('bndbox')
                xmin = bndbox.find('xmin').text
                ymin = bndbox.find('ymin').text
                xmax = bndbox.find('xmax').text
                ymax = bndbox.find('ymax').text
                height = float(ymax) - float(ymin)
                width = float(xmax) - float(xmin)
                self.parse_item_dict(
                    height_item_dict, class_name, file_name, height)  # 高和宽各处理一次
                self.parse_item_dict(
                    width_item_dict, class_name, file_name, width)

            else:
                print(f"Class {class_name} not found in CLASSES")

    def parse_item_dict(self, item_dict, class_name, file_name, data):
        item = item_dict[class_name]
        if (item[self.divide_]):
            if (data > item[self.sec_num_]):
                if (file_name not in item_dict[class_name][self.total_]):
                    item_dict[class_name][self.total_].append(file_name)
            elif (data < item[self.fir_num_] and data > item[self.fir_num_]):
                interval_key = str(item[self.fir_num_]) + \
                    "-" + str(item[self.sec_num_])
                if (file_name not in item_dict[class_name][interval_key]):
                    item_dict[class_name][interval_key].append(file_name)
            elif (data < item[self.fir_num_]):
                int_part = int(data//item[self.parts_size_])  # 确定整除部分所属的区间
                interval_key = str(int_part*item[self.parts_size_]) + \
                    "-" + str((int_part+1)*item[self.parts_size_])
                if (file_name not in item_dict[class_name][interval_key]):
                    item_dict[class_name][interval_key].append(file_name)

        else:
            if (file_name not in item_dict[class_name][self.total_]):
                item_dict[class_name][self.total_].append(file_name)

    def load_dict(self, type):
        height_save_folder_path = os.path.join(
            self.save_folder_, type, "height.pkl")
        width_save_folder_path = os.path.join(
            self.save_folder_, type, "width.pkl")
        with open(height_save_folder_path, 'rb') as file:
            loaded_height_dict = pickle.load(file)
            # print(loaded_height_dict)

        with open(width_save_folder_path, 'rb') as file:
            loaded_width_dict = pickle.load(file)
            # print(loaded_width_dict)
        return loaded_height_dict, loaded_width_dict

    def plot_dict_data(self, type):
        loaded_height_dict, loaded_width_dict = self.load_dict(type)
        plot_folder = os.path.join(self.save_folder_, type)
        self.plot_dict_data_item(loaded_height_dict, plot_folder, "height")
        self.plot_dict_data_item(loaded_width_dict, plot_folder, "width")

    def plot_dict_data_item(self, loaded_dict, plot_folder, picture_type):
        for class_name in loaded_dict:
            item_data = loaded_dict[class_name]
            if (item_data[self.divide_]):  # 只有分了区间的才画图
                count_dict = {}
                for key, value in item_data.items():
                    if (isinstance(value, list)):
                        count_dict[key] = len(value)
                plt.figure()
                plt.bar(count_dict.keys(), count_dict.values())
                for i, v in enumerate(count_dict.values()):
                    plt.text(i, v + 0.1, str(v), ha='center')
                plt.xticks(rotation='vertical')
            save_path = os.path.join(
                plot_folder, f'{picture_type}_distribution_{class_name}.png')
            plt.savefig(save_path)

    def from_dict_find_abnormal_picture(self):

        for folder in self.folders_list_:
            height_folder_path = os.path.join(
                self.save_folder_, folder, "height")
            width_folder_path = os.path.join(
                self.save_folder_, folder, "width")
            if not os.path.exists(height_folder_path):
                os.mkdir(height_folder_path)
            if not os.path.exists(width_folder_path):
                os.mkdir(width_folder_path)
            file_suffix = self.get_suffix()
            file_folder = os.path.join(
                self.img_folder_, folder, file_suffix)
            height_dict, width_dict = self.load_dict(folder)
            if (folder != "background"):
                continue
            self.find_class_abnormal_picture(
                height_folder_path, file_folder, height_dict)
            self.find_class_abnormal_picture(
                width_folder_path, file_folder, width_dict)

    def find_class_abnormal_picture(self, save_path, picture_path, item_dict):
        for class_name in self.class_:
            destination_path = os.path.join(save_path, class_name)
            if not os.path.exists(destination_path):
                os.makedirs(destination_path)
            if (not item_dict[class_name][self.divide_]):
                continue
            abnormal_list = item_dict[class_name][self.total_]
            if (len(abnormal_list) == 0):
                continue
            self.copy_files_matching_dict(
                picture_path, destination_path, abnormal_list)

    def copy_files_matching_dict(self, source_folder, destination_folder, abnormal_list):
        for file_name_with_extension in os.listdir(source_folder):
            file_name = os.path.splitext(file_name_with_extension)[0]

            if file_name in abnormal_list:
                # 构建源文件和目标文件路径
                source_file = os.path.join(
                    source_folder, file_name_with_extension)
                destination_file = os.path.join(
                    destination_folder, file_name_with_extension)

                # 复制文件
                shutil.copyfile(source_file, destination_file)


type_list = ["visDrone", "gongdi", "dianli", "background", "other", "soda"]
label_folder = '/mnt/nfs_105/dataset/handle_label/'
img_folder = '/mnt/nfs_105/dataset/'
save_folder = '/opt/users/lwk/sc_submit_handle/distriDict'
BDD = BuildDistriDict(label_folder, img_folder, save_folder)
# BDD.build_dict("background")
# BDD.load_dict("background")
# BDD.from_dict_find_abnormal_picture()
BDD.plot_dict_data("background")
