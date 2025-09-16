# 对需要增强的数据集进行操作,从enhance文件夹读取数据，保存到enhance_process文件夹里
# 包括 全部缩小，每次缩小增加一倍，直到head或者helmet处于15到50的区间，并将所有的缩小因子提取
# 包括 放大1.5倍，2倍
import os
import xml.etree.ElementTree as ET
from copy import deepcopy
import shutil
import cv2
import random
import sys
from multiprocessing import Pool
# from albumentations import *

sys.path.append('./src')
from tools.fileTools import make_dir,get_folder_list
from config.common import cut_size

class EnhanceProcess():
    def __init__(self, label_folder, img_folder, save_label_folder, save_img_folder,action):
        self.enhance_process_class_ = ['head','helmet']
        self.label_folder_ = label_folder
        self.img_folder_ = img_folder
        self.save_label_folder_ = save_label_folder
        self.save_img_folder_ = save_img_folder
        self.delete_edge_ = 4  # 缩小值边界
        self.reduce_judge_class_ =['head','helmet']  #缩小后图片校验是否小于边界值的类别
        self.is_reduce_judge_ = True  #是否开启缩小图片校验
        self.enhance_folder_ = 'enhance'
        self.enhance_process_folder_ = 'enhance_process'  # 制作需要图像增强的文件夹名称
        
        #缩小范围15-30
        self.folders_list_ = ['dianli','perDrone']
        #缩小范围15-20,21-30两次，再加上jpeg损失
        # self.folders_list_ = ['gongdi','zengceng','yzc_images','yzc_images_add','ltgs','xn_video']
        self.adapt_reduce_ = True   #是否自适应计算缩小倍数
        self.up_edge_ = 30    #自适应计算缩小上边界
        self.down_edge_ = 15  #自适应计算缩小下边界
        self.max_number_= 1   #自适应计算每个列表最多存储的缩小因子
        self.start_jpeg_loss_ = False #是否对缩小图片使用jpeg损失
        
        self.action_ = action  #需要做哪些操作 all 放大与缩小， reduce 缩小， amplify 放大 
        self.cut_size_ = cut_size  #切图的尺寸
        self.init_head_ = 1000000
        self.pool_size_ = 96

    def get_data(self):
        for folder in self.folders_list_:
            label_final_folder = os.path.join(
                self.label_folder_, folder, self.enhance_folder_)
            label_final_save_folder = os.path.join(
                self.save_label_folder_, folder, self.enhance_process_folder_)

            img_final_folder = os.path.join(
                self.img_folder_, folder, self.enhance_folder_)
            img_final_save_folder = os.path.join(
                self.save_img_folder_, folder, self.enhance_process_folder_)

            make_dir(label_final_save_folder)
            make_dir(img_final_save_folder)
            pool = Pool(self.pool_size_)
            files = os.listdir(img_final_folder)
            pool.starmap(self.process_file, [(file, img_final_folder, label_final_folder, label_final_save_folder, img_final_save_folder,self.action_) for file in files])
            pool.close()
            pool.join() 
    
    def process_file(self, file_name_with_extension, img_final_folder, label_final_folder, label_final_save_folder, img_final_save_folder, action_):
        print(f"process file: {file_name_with_extension}")
        file_name = os.path.splitext(file_name_with_extension)[0]
        label_name_with_extension = file_name + '.xml'
        source_label_file = os.path.join(label_final_folder, label_name_with_extension)
        source_img_file = os.path.join(img_final_folder, file_name_with_extension)
        if action_ == 'all' or action_ == 'reduce':
            # 缩小
            self.reduce_or_amplify(source_label_file, source_img_file,
                                label_final_save_folder, img_final_save_folder, file_name_with_extension, 'reduce')
        if action_ == 'all' or action_ == 'amplify':
            # 放大
            self.reduce_or_amplify(source_label_file, source_img_file,
                                label_final_save_folder, img_final_save_folder, file_name_with_extension, 'amplify')
    
    def reduce_or_amplify(self, source_label_file, source_img_file, label_final_save_folder, img_final_save_folder, file_name_with_extension, type):  #将所有放大缩小图片放置一起，并加后缀名称
        factors_list = []
        if (type == 'reduce'): 
            if(self.adapt_reduce_):
                minimum_head = self.get_min_head(source_label_file)
                if(minimum_head==self.init_head_): return
                img = cv2.imread(source_img_file)
                height, width, _ = img.shape
                factors_list = self.get_reduction_factors(minimum_head, height, width)
                if(len(factors_list)==0): return 
            else:    #不自适应只固定缩小一倍
                factors_list = [2]
        elif (type == 'amplify'):
            factors_list = [1.5, 2]
        for factor in factors_list:
            extra_name = '_'+ type + '_' + str(int(factor*10))  #倍数乘以10以便遍历能找到
            file = os.path.splitext(file_name_with_extension)
            file_name, img_suffix = file[0], file[1]  # 图片名称，图片后缀
            xml_suffix = '.xml'
            destination_img_file = os.path.join(
                img_final_save_folder, file_name + extra_name +img_suffix)
            destination_label_file = os.path.join(
                label_final_save_folder, file_name + extra_name + xml_suffix)
            self.img_and_xml_process(source_img_file, source_label_file,
                                     destination_img_file, destination_label_file, type, factor)
            

    def get_transform(self):
        '''
        这里修改需要图像增强的具体方法
        :return:
        '''
        transform = Compose([
            # 图像均值平滑滤波。
            RandomBrightnessContrast(brightness_limit=(-0.11, -0.109),contrast_limit = (-0.11, -0.109), p=0.3),
            ImageCompression(quality_lower=50, p=0.3),
            Blur(blur_limit=(3,5),p=1),
            # MotionBlur(p=1),   # 使用随机大小的内核将运动模糊应用于输入图像。
            # MedianBlur(blur_limit=3, p=1),    # 中值滤波
            # GaussNoise(var_limit=(0, 1),mean=0,per_channel=True,p=1),
        ])
        return transform
 
    def augmentations(self, image):
        transform = self.get_transform()
        transformed = transform(image=image)
        augmented_image = transformed['image']
        return augmented_image

    def add_jpeg_loss(self, img, min_quality=30, max_quality=90):
        """Apply JPEG compression loss with a random quality within a defined range."""
        quality = random.randint(min_quality, max_quality)  # Random quality between min and max
        encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), quality]
        _, encoded_img = cv2.imencode('.jpeg', img, encode_param)
        jpeg_loss_img = cv2.imdecode(encoded_img, cv2.IMREAD_COLOR)
        return jpeg_loss_img

    def img_and_xml_process(self, source_img_file, source_label_file, destination_img_file, destination_label_file, type, factor):
        img = cv2.imread(source_img_file)
        height, width, _ = img.shape
        if (type == 'reduce'):  # 图片缩小 
            if(self.xml_process(source_label_file,destination_label_file, type, factor)):
                resized_image = cv2.resize(
                    img, (int(width//factor), int(height//factor)), interpolation=cv2.INTER_AREA)
                # augmented_image = self.augmentations(resized_image)
                if(self.start_jpeg_loss_):
                    jpeg_loss_image = self.add_jpeg_loss(resized_image)
                    cv2.imwrite(destination_img_file, jpeg_loss_image)
                else:  
                    cv2.imwrite(destination_img_file, resized_image)    
        elif (type == 'amplify'):
            self.xml_process(source_label_file,
                             destination_label_file, type, factor)
            resized_image = cv2.resize(
                img, (int(width*factor), int(height*factor)), interpolation=cv2.INTER_AREA)
            cv2.imwrite(destination_img_file, resized_image)
            

    def xml_process(self, source_label_file, destination_label_file, type, factor):
        shutil.copyfile(source_label_file, destination_label_file)
        tree = ET.parse(destination_label_file)
        root = tree.getroot()
        for obj in root.findall('object'):
            actual_factor = 1
            if (type == 'reduce'):
                actual_factor = float(1 / factor)
            elif (type == 'amplify'):
                actual_factor = factor
            category = obj.find('name').text
            xmin = int(float(obj.find('bndbox/xmin').text)*actual_factor)
            ymin = int(float(obj.find('bndbox/ymin').text)*actual_factor)
            xmax = int(float(obj.find('bndbox/xmax').text)*actual_factor)
            ymax = int(float(obj.find('bndbox/ymax').text)*actual_factor)
            obj.find('bndbox/xmin').text = str(xmin)
            obj.find('bndbox/ymin').text = str(ymin)
            obj.find('bndbox/xmax').text = str(xmax)
            obj.find('bndbox/ymax').text = str(ymax)
            if(self.is_reduce_judge_ and type=='reduce' and category in self.reduce_judge_class_):  
                if(ymax-ymin<self.delete_edge_ or xmax-xmin<self.delete_edge_):  
                    os.remove(destination_label_file)
                    return False  #有小于边界目标的直接返回，不存储该xml
        tree.write(destination_label_file)
        return True

    def get_min_head(self, label_file):
        tree = ET.parse(label_file)
        root = tree.getroot()
        # 遍历label文件中的每个对象
        minimum_head = self.init_head_  # 确定一张图中最小的头，进而确定缩小倍数
        for obj in root.findall('object'):
            # 读取边界框坐标
            category = obj.find('name').text
            if (category in self.reduce_judge_class_):
                xmin = int(float(obj.find('bndbox/xmin').text))
                ymin = int(float(obj.find('bndbox/ymin').text))
                xmax = int(float(obj.find('bndbox/xmax').text))
                ymax = int(float(obj.find('bndbox/ymax').text))
                height_minus = ymax - ymin
                width_minus = xmax - xmin
                min_edge = min(height_minus, width_minus)  # 由高和宽的短边确定
                if (min_edge < minimum_head):
                    minimum_head = min_edge
        return minimum_head

    def get_reduction_factors(self, data, height, width):  # 缩小倍数列表
        factors = []
        factor = 1
        while self.down_edge_ <= data // factor :
            img_scale = max(height//factor,width//factor)
            if(img_scale<self.cut_size_ and data//factor <=self.up_edge_):  #只添加小于切图尺寸的图，如果大于切图尺寸，切图后也会做letterbox
                factors.append(factor)
            factor += 0.1
                # 设定要选择的随机数的个数
        if(len(factors)>self.max_number_):
            random_choices = random.sample(factors, self.max_number_)    
            factors = list(random_choices)
        return factors


# img_folder = '/mnt/nfs_105/dataset_new/'
# label_folder = '/mnt/nfs_105/dataset_new/handle_label/'

# # 存储的label和img都是在原始数据上增加文件夹保存
# save_img_folder = '/mnt/nfs_105/dataset_new/'
# save_label_folder = '/mnt/nfs_105/dataset_new/handle_label/'

# 存储的label和img都是在原始数据上增加文件夹保存
save_img_folder = '/workspace/liling/data/dataset/'
save_label_folder = '/workspace/liling/data/dataset/handle_label/'

img_folder = '/workspace/liling/data/dataset/'
label_folder = '/workspace/liling/data/dataset/handle_label/'



action = 'reduce'
EP = EnhanceProcess(label_folder, img_folder,
                    save_label_folder, save_img_folder,action)
EP.get_data()
