import xml.etree.ElementTree as ET
import cv2
import numpy as np
import random
import os
import shutil
import copy
import sys
sys.path.append('./src')



class Adjust:
    def __init__(self,
                 input_img_folder,
                 output_img_folder,
                 input_xml_folder,
                 output_xml_folder,
                 ):

        self.input_img_folder_ = input_img_folder  # 输入图片文件夹
        self.output_img_folder_ = output_img_folder  # 输出图片文件夹
        self.input_xml_folder_ = input_xml_folder  # 输入图片xml
        self.output_xml_folder_ = output_xml_folder  # 输出图片xml
        self.file_len_ = self.count_files_in_directory(
            self.input_img_folder_)  # 文件总数
        # self.count_max_ = int(self.file_len_/4)  # 四类等分，每类只占25%
        self.count_max_ = int(self.file_len_/3)  # 数据不均匀，暂时三等分
        self.extract_class_ = ['ground', 'offground']  # 需要做放大的两类
        self.cropped_size_ = 200  # 截取图片尺寸
        self.output_size_ = 800   # 输出的图片尺寸
        self.scale_factor_ = self.output_size_ / self.cropped_size_  # 计算缩放比例
        self.max_select_ = 3  # 一张图片被截取的最大数量
        self.max_area_ = 10000  # 截取面积，超过该值不进行图片截取，只将小目标放大
        self.count_border_ = 2000  # 根据概率分布，以面积值2000作为边界，每一类各占图片数量总数的25%
        self.less_ground_count_ = 0  # ground类别少于边界的统计值
        self.more_ground_count_ = 0  # ground类别多于边界的统计值
        self.less_offground_count_ = 0  # offground类别少于边界的统计值
        self.more_offground_count_ = 0  # offground类别多于边界的统计值

    def count_files_in_directory(self, directory):
        file_count = 0
        for root, dirs, files in os.walk(directory):
            file_count += len(files)
        return file_count

    def getXmlXY(self, obj):
        xmin = float(obj.find('bndbox/xmin').text)
        ymin = float(obj.find('bndbox/ymin').text)
        xmax = float(obj.find('bndbox/xmax').text)
        ymax = float(obj.find('bndbox/ymax').text)
        return xmin, ymin, xmax, ymax

    def extract_list(self, root, image):  # 提取所需要框的类型
        image_height, image_width, _ = image.shape
        cropped_box_list = []
        # 处理每个object
        for obj in root.findall('object'):  # 先提取框
            name = obj.find('name').text
            if name not in self.extract_class_:  # 只提取这两种类型
                continue
            xmin, ymin, xmax, ymax = self.getXmlXY(obj)
            area = (ymax-ymin) * (xmax-xmin)
            if (self.max_area_ < area):  # 目标框的面积超过最大阈值，不处理
                continue

            # 计算截取区域的位置
            center_x = (xmin + xmax) / 2
            center_y = (ymin + ymax) / 2
            half_width = self.cropped_size_ / 2
            half_height = self.cropped_size_ / 2
            x1 = int(center_x - half_width)
            y1 = int(center_y - half_height)
            x2 = int(center_x + half_width)
            y2 = int(center_y + half_height)
            if x1 < 0 or y1 < 0 or x2 > image_width or y2 > image_height:  # 确保截取区域不超过尺寸
                continue

            # 截取区域
            new_box = [y1, y2, x1, x2]
            if (len(cropped_box_list) == 0):
                if (not self.count(name, area)):  # 超出类别需要的总数，不再进行统计
                    continue
                cropped_box_list.append((name, new_box))
            elif (len(cropped_box_list) >= self.max_select_):  # 一张图片最多选取max_select部分
                break
            else:
                is_overlap = False
                for item in cropped_box_list:  # 判断新增加的box是否和已有的box有重叠
                    box = item[1]
                    if (x2 <= box[2] or x1 >= box[3] or y2 <= box[0] or y1 >= box[1]):
                        continue
                    else:
                        is_overlap = True
                        break
                if not is_overlap:  # 和之前区域没有重叠区域才添加
                    if (not self.count(name, area)):
                        continue
                    cropped_box_list.append((name, new_box))
        return cropped_box_list

    def count(self, name, area):   # 超出每一类的统计数量不予处理
        if (name == "ground" and area < self.count_border_):
            if (self.count_max_ > self.less_ground_count_):
                self.less_ground_count_ += 1
                return True
            else:
                return False
        if (name == "ground" and area >= self.count_border_):
            if (self.count_max_ > self.more_ground_count_):
                self.more_ground_count_ += 1
                return True
            else:
                return False
        if (name == "offground" and area < self.count_border_):
            if (self.count_max_ > self.less_offground_count_):
                self.less_offground_count_ += 1
                return True
            else:
                return False
        if (name == "offground" and area >= self.count_border_):
            if (self.count_max_ > self.more_offground_count_):
                self.more_offground_count_ += 1
                return True
            else:
                return False

    # 先截取320*320 ，再放大到960*960同时更新xml文件
    def zoom_adjust(self):
        temp_output_img_folder = os.path.join(
            self.output_img_folder_, "zoom")
        os.makedirs(temp_output_img_folder, exist_ok=True)
        temp_output_xml_folder = os.path.join(
            self.output_xml_folder_, "zoom")
        os.makedirs(temp_output_xml_folder, exist_ok=True)
        for filename in os.listdir(self.input_img_folder_):
            print(f"process {filename}", self.less_ground_count_,
                  self.more_ground_count_, self.less_offground_count_,  self.more_offground_count_)
            if filename.endswith(".jpg") or filename.endswith(".jpeg") or filename.endswith(".png"):
                img_path = os.path.join(self.input_img_folder_, filename)
                # 获取图片文件名
                image_filename = img_path.split("/")[-1]
                # 构建对应的xml文件名
                xml_filename = os.path.splitext(image_filename)[0] + ".xml"
                # 构建xml文件路径
                xml_path = os.path.join(self.input_xml_folder_, xml_filename)
                if os.path.exists(xml_path):
                    # 读取XML文件
                    tree = ET.parse(xml_path)
                    root = tree.getroot()

                    # 读取原始图像
                    image = cv2.imread(img_path)
                    cropped_box_list = self.extract_list(root, image)

                    if (len(cropped_box_list) == 0):
                        continue
                    for item in cropped_box_list:  # 再提取xml
                        box = item[1]
                        ymin_edge, ymax_edge, xmin_edge, xmax_edge = box[0], box[1], box[2], box[3]
                        root_copy = copy.deepcopy(root)
                        for obj in root_copy.findall('object'):
                            xmin, ymin, xmax, ymax = self.getXmlXY(obj)
                            # 检查对象是否在边界框内
                            if not (xmin >= xmin_edge and ymin >= ymin_edge and xmax <= xmax_edge and ymax <= ymax_edge):
                                # 创建新的对象元素
                                root_copy.remove(obj)
                            else:
                                new_xmin = (xmin - xmin_edge) * \
                                    self.scale_factor_
                                new_ymin = (ymin - ymin_edge) * \
                                    self.scale_factor_
                                new_xmax = (xmax - xmin_edge) * \
                                    self.scale_factor_
                                new_ymax = (ymax - ymin_edge) * \
                                    self.scale_factor_

                                # 更新XML中的坐标值
                                obj.find(
                                    'bndbox/xmin').text = str(int(new_xmin))
                                obj.find(
                                    'bndbox/ymin').text = str(int(new_ymin))
                                obj.find(
                                    'bndbox/xmax').text = str(int(new_xmax))
                                obj.find(
                                    'bndbox/ymax').text = str(int(new_ymax))

                        # 存储xml
                        xml_output_filename = os.path.splitext(
                            image_filename)[0] + f"_zoom_{ymin_edge}_{ymax_edge}_{xmin_edge}_{xmax_edge}.xml"
                        xml_output_path = os.path.join(
                            temp_output_xml_folder, xml_output_filename)
                        ET.ElementTree(root_copy).write(xml_output_path)

                        # 存储图像
                        cropped_image = image[ymin_edge: ymax_edge,
                                              xmin_edge: xmax_edge]
                        cropped_image_resized = cv2.resize(
                            cropped_image, (self.output_size_, self.output_size_), interpolation=cv2.INTER_AREA)
                        img_extension = os.path.splitext(filename)[1]
                        img_output_filename = os.path.splitext(
                            filename)[0] + f"_zoom_{ymin_edge}_{ymax_edge}_{xmin_edge}_{xmax_edge}" + img_extension
                        img_output_path = os.path.join(
                            temp_output_img_folder, img_output_filename)
                        cv2.imwrite(img_output_path, cropped_image_resized)

    def flipped_adjust(self):
        temp_output_img_folder = os.path.join(
            self.output_img_folder_, "flipped")
        os.makedirs(temp_output_img_folder, exist_ok=True)
        temp_output_xml_folder = os.path.join(
            self.output_xml_folder_, "flipped")
        os.makedirs(temp_output_xml_folder, exist_ok=True)
        for filename in os.listdir(self.input_img_folder_):
            print(f"process {filename}")
            if filename.endswith(".jpg") or filename.endswith(".jpeg") or filename.endswith(".png"):
                img_path = os.path.join(self.input_img_folder_, filename)
                # 获取图片文件名
                image_filename = img_path.split("/")[-1]
                # 构建对应的xml文件名
                xml_filename = os.path.splitext(image_filename)[0] + ".xml"
                # 构建xml文件路径
                xml_path = os.path.join(self.input_xml_folder_, xml_filename)
                if os.path.exists(xml_path):
                    img = cv2.imread(img_path)
                    # 1水平翻转， 0垂直翻转  -1垂直水平翻转
                    flipped_code = random.choice([0, 1, -1])
                    flipped_img = cv2.flip(img, flipped_code)
                    # 读取xml文件
                    tree = ET.parse(xml_path)
                    root = tree.getroot()

                    # 获取图片的宽度和高度
                    img_width = img.shape[1]
                    img_height = img.shape[0]

                    # 遍历xml文件中的所有object
                    for obj in root.findall('object'):
                        # 获取box的坐标
                        xmin, ymin, xmax, ymax = self.getXmlXY(obj)
                        if flipped_code == 1:  # 水平翻转
                            new_xmin = img_width - xmax
                            new_xmax = img_width - xmin
                            obj.find('bndbox/xmin').text = str(new_xmin)
                            obj.find('bndbox/xmax').text = str(new_xmax)
                        elif flipped_code == 0:  # 垂直翻转
                            new_ymin = img_height - ymax
                            new_ymax = img_height - ymin
                            obj.find('bndbox/ymin').text = str(new_ymin)
                            obj.find('bndbox/ymax').text = str(new_ymax)
                        elif flipped_code == -1:  # 水平垂直翻转
                            new_xmin = img_width - xmax
                            new_xmax = img_width - xmin
                            new_ymin = img_height - ymax
                            new_ymax = img_height - ymin
                            obj.find('bndbox/xmin').text = str(new_xmin)
                            obj.find('bndbox/xmax').text = str(new_xmax)
                            obj.find('bndbox/ymin').text = str(new_ymin)
                            obj.find('bndbox/ymax').text = str(new_ymax)

                    # Save modified XML file
                    xml_output_filename = os.path.splitext(
                        image_filename)[0] + "_flipped.xml"
                    xml_output_path = os.path.join(
                        temp_output_xml_folder, xml_output_filename)
                    tree.write(xml_output_path)

                    # Save flipped image
                    img_extension = os.path.splitext(filename)[1]
                    img_output_filename = os.path.splitext(
                        filename)[0] + "_flipped" + img_extension
                    img_output_path = os.path.join(
                        temp_output_img_folder, img_output_filename)
                    cv2.imwrite(img_output_path, flipped_img)

    def color_adjust(self):
        temp_output_img_folder = os.path.join(self.output_img_folder_, "color")
        os.makedirs(temp_output_img_folder, exist_ok=True)
        temp_output_xml_folder = os.path.join(self.output_xml_folder_, "color")
        os.makedirs(temp_output_xml_folder, exist_ok=True)
        for filename in os.listdir(self.input_img_folder_):
            print(f"process {filename}")
            # 读取图片
            image = cv2.imread(os.path.join(
                self.input_img_folder_, filename))

            # 调整亮度和对比度
            alpha = random.uniform(0.1, 2)
            beta = random.randint(-100, 100)
            adjusted_image = cv2.convertScaleAbs(image, alpha=alpha, beta=beta)

            output_file_name, ext = os.path.splitext(filename)
            if ext.lower() in ['.jpg', '.jpeg', '.png']:
                output_file_name = output_file_name + '_color' + ext
            else:
                output_file_name = output_file_name + '_color.jpg'

            cv2.imwrite(os.path.join(temp_output_img_folder,
                        output_file_name), adjusted_image)

        # 获取文件夹中所有XML文件的文件名
        xml_files = [f for f in os.listdir(
            self.input_xml_folder_) if f.endswith('.xml')]

        # 遍历每个XML文件
        for xml_file in xml_files:
            # 生成新文件名
            new_xml_file = os.path.splitext(xml_file)[0] + '_color.xml'

            # 重命名文件并移动到输出文件夹
            old_path = os.path.join(self.input_xml_folder_, xml_file)
            new_path = os.path.join(temp_output_xml_folder, new_xml_file)
            shutil.copy(old_path, new_path)


if __name__ == "__main__":
    # xml文件里图片的名称不需要处理，如需处理再分别遍历重写命名

    # input_img_folder = "/opt/users/huangzhi/yolo8/datasets/sc_raw/soda/images/"
    # input_xml_folder = "/opt/users/huangzhi/yolo8/datasets/sc_raw/handle_label/soda/"
    # output_img_folder = "/mnt/nfs_105/dataset/soda/"
    # output_xml_folder = "/mnt/nfs_105/dataset/handel_label_adjust/soda/"

    input_img_folder = "/mnt/select_other_finish/"
    input_xml_folder = "/mnt/nfs_105/dataset/handel_label_adjust/background/raw/"
    output_img_folder = "/mnt/nfs_105/dataset/background/"
    output_xml_folder = "/mnt/nfs_105/dataset/handel_label_adjust/background/"

    adjust = Adjust(input_img_folder, output_img_folder,
                    input_xml_folder, output_xml_folder)

    # # 保存翻转调整的图片和xml
    # adjust.flipped_adjust()
    # # 保存采样放大的图片和xml
    # adjust.zoom_adjust()
    # # 保存颜色对比度调整的图片和xml
    # adjust.color_adjust()
