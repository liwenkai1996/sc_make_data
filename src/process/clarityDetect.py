# 利用程序检测图片的清晰度并保存到csv中
import os
import numpy as np
import cv2
import math
import xml.etree.ElementTree as ET
import pandas as pd
import shutil
import sys
sys.path.append('./src')
from tools.imgTools import draw_boxes_from_xml
from tools.fileTools import make_dir

class CalarityDectect:
    def __init__(self, label_folder, blur_img_folder, clearness_img_folder):
        self.blur_img_folder_ = blur_img_folder
        self.clearness_folder_ = clearness_img_folder
        self.label_folder_ = label_folder
        self.crop_class_ = ['ground', 'offground']  # 需要在图片截取区域的类别
        self.data_list_ = []
        self.data_list_.append({'file_name': "清晰图片"})
        print("清晰图片")
        self.dectect(self.clearness_folder_)
        self.data_list_.append({'file_name': "模糊图片"})
        print("模糊图片")
        self.dectect(self.blur_img_folder_)
        df = pd.DataFrame(self.data_list_)
        df.to_csv('clarity.csv', index=False)

    def dectect(self, folder):
        for file_name_with_extension in os.listdir(folder):
            img_file = os.path.join(folder, file_name_with_extension)
            file_name = os.path.splitext(file_name_with_extension)[0]

            print(img_file)
            raw_img = cv2.imread(img_file)
            gray_img = cv2.cvtColor(raw_img, cv2.COLOR_BGR2GRAY)
            label_file = os.path.join(self.label_folder_, file_name+'.xml')
            crop_box_list = CalarityDectect.get_boxes_list(
                label_file, self.crop_class_)
            brenner_list, EOG_list, roberts_list, Laplacian_list, SMD_list, SMD2_list, sobel_list, fft_list = [
            ], [], [], [], [], [], [], []
            for box in crop_box_list:
                xmin, ymin, xmax, ymax = box[0], box[1], box[2], box[3]
                cropped_image = gray_img[ymin:ymax, xmin:xmax]
                # print(cropped_image.shape, xmin, ymin, xmax, ymax)
                width, height = cropped_image.shape[0], cropped_image.shape[1]
                if (width == 0 or height == 0):
                    continue
                # cv2.imwrite('cropped_image.jpg', cropped_image)
                brenner_list.append(CalarityDectect.brenner(cropped_image))
                EOG_list.append(self.EOG(cropped_image))
                roberts_list.append(self.roberts(cropped_image))
                Laplacian_list.append(self.Laplacian(cropped_image))
                SMD_list.append(self.SMD(cropped_image))
                SMD2_list.append(self.SMD2(cropped_image))
                sobel_list.append(self.sobel_sharpness(cropped_image))
                fft_list.append(self.fft(cropped_image))
            brenner_value = int(np.mean(brenner_list))
            EOG_value = int(np.mean(EOG_list))
            roberts_value = int(np.mean(roberts_list))
            Laplacian_value = int(np.mean(Laplacian_list))
            SMD_value = int(np.mean(SMD_list))
            SMD2_value = int(np.mean(SMD2_list))
            sobel_value = int(np.mean(sobel_list))
            fft_value = int(np.mean(fft_list))
            data = {
                'file_name': file_name,
                'brenner_value': brenner_value,
                'EOG_value': EOG_value,
                'roberts_value': roberts_value,
                'Laplacian_value': Laplacian_value,
                'SMD_value': SMD_value,
                'SMD2_value': SMD2_value,
                'sobel_value': sobel_value,
                'fft_value': fft_value
            }
            self.data_list_.append(data)

    @staticmethod
    def get_boxes_list(label_file, crop_class):
        crop_box_list = []
        # 复制原始label文件
        tree = ET.parse(label_file)
        root = tree.getroot()
        # 遍历label文件中的每个对象
        for obj in root.findall('object'):
            # 读取边界框坐标
            category = obj.find('name').text
            if (category in crop_class):
                xmin = int(float(obj.find('bndbox/xmin').text))
                ymin = int(float(obj.find('bndbox/ymin').text))
                xmax = int(float(obj.find('bndbox/xmax').text))
                ymax = int(float(obj.find('bndbox/ymax').text))
                crop_box_list.append([xmin, ymin, xmax, ymax])
        return crop_box_list

    @staticmethod
    def brenner(img):
        '''
        :param img:narray 二维灰度图像
        :return: int 图像越清晰越大
        '''
        shapes = np.shape(img)
        output = 0
        for x in range(0, shapes[0]-2):
            for y in range(0, shapes[1]):
                output += (int(img[x+2, y])-int(img[x, y]))**2
        return output

    def EOG(self, img):
        '''
        :param img:narray 二维灰度图像
        :return: int 图像越清晰越大
        '''
        shapes = np.shape(img)
        output = 0
        for x in range(0, shapes[0]-1):
            for y in range(0, shapes[1]-1):
                output += ((int(img[x+1, y])-int(img[x, y]))
                           ** 2+(int(img[x, y+1])-int(img[x, y]))**2)
        return output

    def roberts(self, img):
        '''
        :param img:narray 二维灰度图像
        :return: int 图像越清晰越大
        '''
        shapes = np.shape(img)
        output = 0
        for x in range(0, shapes[0]-1):
            for y in range(0, shapes[1]-1):
                output += ((int(img[x+1, y+1])-int(img[x, y]))
                           ** 2+(int(img[x+1, y])-int(img[x, y+1]))**2)
        return output

    def Laplacian(self, img):
        '''
        :param img:narray 二维灰度图像
        :return: int 图像越清晰越大
        '''
        return cv2.Laplacian(img, cv2.CV_64F).var()

    def SMD(self, img):
        '''
        :param img:narray 二维灰度图像
        :return: int 图像越清晰越大
        '''
        shape = np.shape(img)
        output = 0
        for x in range(1, shape[0]-1):
            for y in range(0, shape[1]):
                output += math.fabs(int(img[x, y])-int(img[x, y-1]))
                output += math.fabs(int(img[x, y]-int(img[x+1, y])))
        return output

    def SMD2(self, img):
        '''
        :param img:narray 二维灰度图像
        :return: int 图像约清晰越大
        '''
        shape = np.shape(img)
        output = 0
        for x in range(0, shape[0]-1):
            for y in range(0, shape[1]-1):
                output += math.fabs(int(img[x, y])-int(img[x+1, y])) * \
                    math.fabs(int(img[x, y]-int(img[x, y+1])))
        return output

    def sobel_sharpness(self, img):

        # 使用Sobel算子计算梯度值
        sobelx = cv2.Sobel(img, cv2.CV_64F, 1, 0, ksize=5)
        sobely = cv2.Sobel(img, cv2.CV_64F, 0, 1, ksize=5)

        # 计算梯度值的平均值
        gradient_magnitude = np.sqrt(sobelx**2 + sobely**2)
        sharpness_score = np.mean(gradient_magnitude)

        return sharpness_score

    def fft(self, img):
        f = np.fft.fft2(img)
        fshift = np.fft.fftshift(f)
        magnitude_spectrum = 20 * np.log(np.abs(fshift))

        # 计算频域图像的能量
        energy = np.sum(magnitude_spectrum)

        return energy


class StatisticsByBrenner:
    def __init__(self, label_folder, img_folder, csv_folder):
        self.img_basic_folder_ = '/mnt/nfs_105/dataset/'
        self.img_folder_ = img_folder
        self.label_folder_ = label_folder
        self.csv_folder_ = csv_folder
        self.crop_class_ = ['ground', 'offground']  # 需要在图片截取区域的类别
        self.data_list_ = []
        self.count_max_ = 20000  # csv中最多保存的数据量
        self.type_list_ = ['other', 'background',
                           'dianli', 'gongdi', 'soda', 'visDrone']
        self.get_img_count_ = 50  # 从csv中获取图片的数量
        self.sorted_name_ = 'min_value'  # csv中需要排序的字段名称

    def detect(self, type):
        count = 0
        for file_name_with_extension in os.listdir(self.img_folder_):
            if (count > self.count_max_):
                break
            img_file = os.path.join(self.img_folder_, file_name_with_extension)
            file_name = os.path.splitext(file_name_with_extension)[0]

            print(img_file)
            raw_img = cv2.imread(img_file)
            gray_img = cv2.cvtColor(raw_img, cv2.COLOR_BGR2GRAY)
            label_file = os.path.join(self.label_folder_, file_name+'.xml')
            if not os.path.exists(label_file):
                continue
            crop_box_list = CalarityDectect.get_boxes_list(
                label_file, self.crop_class_)
            if (len(crop_box_list) == 0):
                continue
            brenner_list = []
            for box in crop_box_list:
                xmin, ymin, xmax, ymax = box[0], box[1], box[2], box[3]
                cropped_image = gray_img[ymin:ymax, xmin:xmax]
                # print(cropped_image.shape, xmin, ymin, xmax, ymax)
                width, height = cropped_image.shape[0], cropped_image.shape[1]
                if (width == 0 or height == 0):
                    continue
                # cv2.imwrite('cropped_image.jpg', cropped_image)
                brenner_list.append(CalarityDectect.brenner(cropped_image))
            Q1_value = int(np.percentile(brenner_list, 25))  # 第一四分位数
            median_value = int(np.percentile(brenner_list, 50))  # 中位数
            Q3_value = int(np.percentile(brenner_list, 75))  # 第三四分位数
            max_value = int(max(brenner_list))
            min_value = int(min(brenner_list))
            mean_value = int(np.mean(brenner_list))
            var_value = int(np.var(brenner_list))
            data = {
                'file_name': file_name,
                'Q1_value': Q1_value,
                'median_value': median_value,
                'Q3_value': Q3_value,
                'max_value': max_value,
                'min_value': min_value,
                'mean_value': mean_value,
                'var_value': var_value,
            }
            self.data_list_.append(data)

            count += 1
        df = pd.DataFrame(self.data_list_)
        csv_name = type + '.csv'
        csv_file = os.path.join(self.csv_folder_, csv_name)
        df.to_csv(csv_file, index=False)

    def get_suffix(self):
        file_suffix = "raw"
        return file_suffix


    def from_csv_get_image(self):

        for type in self.type_list_:
            csv_name = type + '.csv'
            csv_file = os.path.join(self.csv_folder_, csv_name)

            file_suffix = self.get_suffix()
            img_final_folder = os.path.join(
                self.img_basic_folder_, type, file_suffix)
            make_dir(os.path.join(self.csv_folder_, 'img'))
            csv_final_folder = os.path.join(self.csv_folder_, 'img', type)
            make_dir(csv_final_folder)
            if os.path.exists(csv_file):
                df = pd.read_csv(csv_file)
                df_sorted = df.sort_values(
                    by=self.sorted_name_, ascending=True)
                if len(df_sorted) < self.get_img_count_:
                    topKey = df_sorted
                else:
                    topKey = df_sorted.head(self.get_img_count_)
                column_data = topKey['file_name'].tolist()

                for file_name_with_extension in os.listdir(img_final_folder):
                    file_name = os.path.splitext(file_name_with_extension)[0]
                    if (file_name in column_data):
                        print(file_name)
                        source_img_file = os.path.join(
                            img_final_folder, file_name_with_extension)
                        destination_img_file = os.path.join(
                            csv_final_folder, file_name_with_extension)
                        shutil.copyfile(source_img_file, destination_img_file)

class ProcessUtilBrenner:
    def __init__(self, source_label_folder, destination_label_folder, source_img_folder, destination_img_folder):
        self.source_label_folder_ = source_label_folder
        self.destination_label_folder_ = destination_label_folder
        self.source_img_folder_ = source_img_folder
        self.destination_img_folder_ = destination_img_folder
        make_dir(destination_img_folder)
        make_dir(destination_label_folder)
        self.crop_class_ = ['ground', 'offground']  # 需要在图片截取区域的类别
        self.type_list_ = ['other', 'background',
                           'dianli', 'gongdi', 'soda', 'visDrone']
        self.sorted_name_ = 'min_value'  # csv中需要排序的字段名称
        self.brenner_max_ = 1000000   #需要处理的边界
        self.brenner_seg_ = 5  #从0到brenner_max等分的数量
        self.is_divide_ = False
        self.is_Plot_ = False
    
    def get_brenner_list(self,img_file, label_file, crop_class):
        process_box_list = [] #图片中需要处理box的列表
        brenner_list = []   #brenner分数列表
        raw_img = cv2.imread(img_file)
        gray_img = cv2.cvtColor(raw_img, cv2.COLOR_BGR2GRAY)
        tree = ET.parse(label_file)
        root = tree.getroot()
        for obj in root.findall('object'):
            category,xmin,ymin,xmax,ymax = self.get_position(obj)
            if (category in crop_class):
                cropped_image = gray_img[ymin:ymax, xmin:xmax]
                width, height = cropped_image.shape[0], cropped_image.shape[1]
                if (width == 0 or height == 0):
                    continue
                brenner_score = CalarityDectect.brenner(cropped_image)
                brenner_list.append(brenner_score)
                if(brenner_score<self.brenner_max_):
                    process_box_list.append([xmin, ymin, xmax, ymax])     
        return process_box_list, brenner_list
    
    def get_position(self,obj):
        category = obj.find('name').text
        xmin = int(float(obj.find('bndbox/xmin').text))
        ymin = int(float(obj.find('bndbox/ymin').text))
        xmax = int(float(obj.find('bndbox/xmax').text))
        ymax = int(float(obj.find('bndbox/ymax').text))
        return category,xmin,ymin,xmax,ymax
    
    def process(self,source_img_file,source_label_file,destination_img_file,destination_label_file,process_box_list):
       
        shutil.copyfile(source_label_file, destination_label_file)
        self.xml_process(destination_label_file,process_box_list)
        
        if(self.is_Plot_):  #是否绘制保留xml的标签和需要被删除的框体
            draw_boxes_from_xml(destination_label_file, source_img_file, destination_img_file)
            self.plot_delete_brenner(destination_img_file, process_box_list)
        else:  #直接处理
            shutil.copyfile(source_img_file, destination_img_file)
            self.img_process(destination_img_file,process_box_list)
        

    def xml_process(self, destination_label_file,process_box_list):  #在process_box_list里的标签全部删除
        tree = ET.parse(destination_label_file)
        root = tree.getroot()
        for obj in root.findall('object'):
            category,xmin,ymin,xmax,ymax = self.get_position(obj)
            each_box = [xmin,ymin,xmax,ymax]
            for box in process_box_list:
                is_contain = xmin >= box[0] and ymin >= box[1] and xmax <= box[2] and ymax <= box[3]
                is_intersect = self.intersect(each_box,box)
                if is_contain or is_intersect:
                    root.remove(obj)
                    break
        tree.write(destination_label_file)
    
    
    
    
    def intersect(self, box1, box2, ratio=0.7):
        # left, top, right, bottom
        xmin1, ymin1, xmax1, ymax1 = box1
        xmin2, ymin2, xmax2, ymax2 = box2
        # 提取矩形框的坐标
        x1, y1, w1, h1 = xmin1, ymin1, xmax1-xmin1, ymax1-ymin1
        x2, y2, w2, h2 = xmin2, ymin2, xmax2-xmin2, ymax2-ymin2

        # 计算矩形框的面积
        area1 = w1 * h1
        area2 = w2 * h2

        # 计算交叉区域的坐标
        intersection_x = max(min(x1 + w1, x2 + w2) - max(x1, x2), 0)
        intersection_y = max(min(y1 + h1, y2 + h2) - max(y1, y2), 0)

        # 计算交叉区域的面积
        intersection_area = intersection_x * intersection_y

        # 计算相交比例
        if(intersection_area / min(area1,area2)>ratio):
            return True
        else:
            return False

    
    
    
    def plot_delete_brenner(self,destination_img_file, process_box_list):  #将根据brenner过滤分数的框体绘制出来
        destination_img = cv2.imread(destination_img_file)
        for box in process_box_list:
            xmin, ymin, xmax, ymax = box
            cv2.rectangle(destination_img, (xmin, ymin), (xmax, ymax), (0, 0, 255), 2)
        cv2.imwrite(destination_img_file, destination_img)
    
    def img_process(self, destination_img_file, process_box_list):  #对图片做马赛克处理
        destination_img = cv2.imread(destination_img_file)
        for box in process_box_list:
            xmin, ymin, xmax, ymax = box
            mosaic_img = self.gaussian_mosaic(destination_img, xmin, ymin, xmax, ymax)
        cv2.imwrite(destination_img_file, mosaic_img)
        
    def gaussian_mosaic(self, img, x1, y1, x2, y2):
        img[y1:y2, x1:x2, 0] = np.random.normal(size=(y2 - y1, x2 - x1))
        img[y1:y2, x1:x2, 1] = np.random.normal(size=(y2 - y1, x2 - x1))
        img[y1:y2, x1:x2, 2] = np.random.normal(size=(y2 - y1, x2 - x1))
        return img

    
    def start(self):
        for file_name_with_extension in os.listdir(self.source_img_folder_):
            file_name = os.path.splitext(file_name_with_extension)[0]
            source_img_file = os.path.join(self.source_img_folder_, file_name_with_extension)
            source_label_file = os.path.join(self.source_label_folder_, file_name+'.xml')
            
            print(file_name)
            if not os.path.exists(source_label_file):
                continue
            process_box_list, brenner_list = self.get_brenner_list(source_img_file, source_label_file, self.crop_class_)
            destination_img_file =os.path.join(self.destination_img_folder_, file_name_with_extension)
            destination_label_file = os.path.join(self.destination_label_folder_, file_name+'.xml')
            if(len(brenner_list)==0 or len(process_box_list)==0 or min(brenner_list)>self.brenner_max_):  #列表为空或者阈值超过设定值，直接复制img和xml  
                shutil.copyfile(source_img_file, destination_img_file)
                shutil.copyfile(source_label_file, destination_label_file)
                continue

            if(self.is_divide_):    #如果划分档，则根据每个档创建文件夹
                brenner_intervals = np.linspace(0, self.brenner_max_, self.brenner_seg_+1)
                brenner_index = np.digitize(min(brenner_list), brenner_intervals) - 1
                destination_brenner_img_folder=os.path.join(self.destination_img_folder_, str(brenner_index))
                destination_brenner_label_folder=os.path.join(self.destination_label_folder_, str(brenner_index))
                make_dir(destination_brenner_img_folder)
                make_dir(destination_brenner_label_folder)
                destination_img_file =os.path.join(destination_brenner_img_folder, file_name_with_extension)
                destination_label_file = os.path.join(destination_brenner_label_folder, file_name+'.xml')
            
            
            self.process(source_img_file,source_label_file,destination_img_file,destination_label_file,process_box_list)
            

if __name__ == '__main__':
    type_list = ['other', 'background', 'dianli', 'gongdi', 'soda', 'visDrone','perDrone']
    # blur_img_folder = '/opt/users/lwk/sc_submit_handle/testImg/blur'
    # clearness_img_folder = '/opt/users/lwk/sc_submit_handle/testImg/clearness'
    # label_folder = '/mnt/nfs_105/dataset/handle_label/visDrone/enhance'
    # CD = CalarityDectect(label_folder,  blur_img_folder, clearness_img_folder)
    
    

    # img_folder = '/mnt/nfs_105/dataset/visDrone/raw/'
    # label_folder = '/mnt/nfs_105/dataset/handle_label/visDrone/raw/'
    # csv_folder = '/opt/users/lwk/sc_submit_handle/testCsv/'
    # SBB = StatisticsByBrenner(label_folder, img_folder, csv_folder)
    # # SBB.detect('visDrone')
    # SBB.from_csv_get_image()
    
    source_img_folder = '/mnt/nfs_105/dataset_new/soda/raw/'
    destination_img_folder='/mnt/nfs_105/dataset_new/soda/brenner/'
    source_label_folder = '/mnt/nfs_105/dataset_new/handle_label/soda/raw/'
    destination_label_folder = '/mnt/nfs_105/dataset_new/handle_label/soda/brenner/'
    PUB = ProcessUtilBrenner(source_label_folder, destination_label_folder, source_img_folder, destination_img_folder)
    PUB.start()
    

    