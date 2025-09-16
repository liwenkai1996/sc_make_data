# 处理小目标数据集
# 思路
# 设置一个矩形框，从上至下遍历扫图，当框内含有的人的头像或头盔的尺寸小于目标值，
# 则切除这部分图片，随后将不足模型输入尺寸的短边补充到，模型输入尺寸，以方便切图
# 人宽10个像素
import xml.etree.ElementTree as ET
import cv2
import numpy as np
import os
import copy


class SamllObjProcess:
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
        self.filter_class_ = ['head', 'helmet']  # 需要过滤的类别
        self.min_size_ = 9  # 过滤头部的最小尺寸
        self.cut_ratio_ = 0.8  # 一块矩形区域内小于最小尺寸的比例边界
        self.rect_num_ = 5  # 每一张图片切分矩形的数量
        self.height_ = 800  # 图片高度

    def get_xml_xy(self, obj):
        xmin = int(float(obj.find('bndbox/xmin').text))
        ymin = int(float(obj.find('bndbox/ymin').text))
        xmax = int(float(obj.find('bndbox/xmax').text))
        ymax = int(float(obj.find('bndbox/ymax').text))
        return xmin, ymin, xmax, ymax

    def get_img_cut_height(self, image_height, root):
        # 定义矩形的初始位置和大小
        cut_height = 0
        rect_height = int(image_height/self.rect_num_)  # 确保矩形高度为整数
        for y in range(0, image_height, rect_height):
            more_count = 0  # 超过尺寸的统计
            less_count = 0  # 小于尺寸的统计
            for obj in root.findall('object'):
                if obj.find('name').text in self.filter_class_:
                    xmin, ymin, xmax, ymax = self.get_xml_xy(obj)
                    if ymin >= y and ymax <= y + rect_height:
                        if (xmax - xmin) > self.min_size_ and (ymax - ymin) > self.min_size_:
                            more_count += 1
                        else:
                            less_count += 1
            if (less_count == 0):
                if (more_count == 0):  # 都为0可能没找到目标物，继续扫描,最后一次直接赋值并跳出循环
                    if y + rect_height == image_height:
                        cut_height = image_height
                        break
                    continue
                else:       # more_count不等于0，此时可以停止循环，使用cut_height截断图片
                    cut_height = y
                    break
            ratio = less_count/(more_count+less_count)
            if (ratio < self.cut_ratio_):  # ratio值过低，表明超过尺寸的目标达到阈值，可以从这里对图片切片
                cut_height = y
                break
            if y + rect_height == image_height:
                cut_height = image_height
                break
        print(cut_height)
        return cut_height

    def get_new_xml_root(self, root, cut_height):
        root_copy = copy.deepcopy(root)
        for obj in root_copy.findall("object"):
            xmin, ymin, xmax, ymax = self.get_xml_xy(obj)
            if ymax < cut_height or ymin < cut_height:
                root_copy.remove(obj)
            else:
                ymin -= cut_height
                ymax -= cut_height
                obj.find("bndbox").find("ymin").text = str(ymin)
                obj.find("bndbox").find("ymax").text = str(ymax)
        return root_copy

    def padding_image(self, image):
        height, width, _ = image.shape

        # 判断剩余高度
        if height < self.height_:
            # 计算需要填充的高度
            padding_height = self.height_ - height
            # 创建纯色填充
            padding_color = [114, 114, 114]
            padding = np.full((padding_height, width, 3),
                              padding_color, dtype=np.uint8)
            # 将填充加在图片下方
            output_img = np.vstack([image, padding])
            return output_img

    def img_process(self):
        temp_output_img_folder = os.path.join(self.output_img_folder_, "cut")
        os.makedirs(temp_output_img_folder, exist_ok=True)
        temp_output_xml_folder = os.path.join(self.output_xml_folder_, "cut")
        os.makedirs(temp_output_xml_folder, exist_ok=True)
        for filename in os.listdir(self.input_img_folder_):
            print(f"process {filename}")
            # if (filename != "0000106_00673_d_0000050.jpg"):
            #     continue
            # 读取图片
            if filename.endswith(".jpg") or filename.endswith(".jpeg") or filename.endswith(".png"):
                img_path = os.path.join(self.input_img_folder_, filename)
                # 获取图片文件名
                image_filename = img_path.split("/")[-1]
                # 构建对应的xml文件名
                xml_filename = os.path.splitext(image_filename)[0] + ".xml"
                # 构建xml文件路径
                xml_path = os.path.join(self.input_xml_folder_, xml_filename)
                if os.path.exists(xml_path):
                    image = cv2.imread(img_path)
                    tree = ET.parse(xml_path)
                    root = tree.getroot()
                    image_height, image_width, _ = image.shape
                    cut_height = self.get_img_cut_height(image_height, root)
                    if (cut_height == image_height):  # 整幅图都需要过滤直接跳过
                        continue
                    else:
                        # 保存大于cut_height的图片
                        temp_output_img = image[cut_height:, :]
                        output_img = self.padding_image(temp_output_img)
                        img_extension = os.path.splitext(filename)[1]
                        img_output_filename = os.path.splitext(
                            filename)[0] + f"_cut" + img_extension
                        img_output_path = os.path.join(
                            temp_output_img_folder, img_output_filename)

                        # 复制一份新的xml并保存大于cut_height部分的xml
                        new_root = self.get_new_xml_root(root, cut_height)
                        xml_output_filename = os.path.splitext(
                            image_filename)[0] + f"_cut.xml"
                        xml_output_path = os.path.join(
                            temp_output_xml_folder, xml_output_filename)

                        if output_img is not None and new_root is not None:
                            cv2.imwrite(img_output_path, output_img)
                            ET.ElementTree(new_root).write(xml_output_path)


if __name__ == "__main__":
    # xml文件里图片的名称不需要处理，如需处理再分别遍历重写命名

    input_img_folder = "/opt/users/huangzhi/yolo8/datasets/sc_raw/visDrone/images/"
    input_xml_folder = "/opt/users/huangzhi/yolo8/datasets/sc_raw/handle_label/visDrone/"
    output_img_folder = "/mnt/nfs_105/dataset/visDrone/"
    output_xml_folder = "/mnt/nfs_105/dataset/handel_label_adjust/visDrone/"

    sop = SamllObjProcess(input_img_folder, output_img_folder,
                          input_xml_folder, output_xml_folder)

    sop.img_process()
