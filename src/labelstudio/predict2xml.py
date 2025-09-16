import pandas as pd
import os
import ultralytics.engine.results as y_result
from ultralytics import YOLO
import cv2
import sys
sys.path.append('./src')
from config.common import CLASS_CONF_CUT, CLASS_NMS_CUT, OVER_LAP,CLASSES
from tools.convertTools import box_iter, calculate_iou
from tools.cutter import DetectionResult, Cutter
from tools.imgTools import save_img
from tools.fileTools import make_dir
import xml.etree.ElementTree as ET
from xml.dom.minidom import parseString
import math

#todo 模型训练旋转后需要适配


#利用模型预测，并预测结果转为xml
class Predict2xml:
    def __init__(self,input_folder,output_folder,except_folder=None):
        
        self.model_ = YOLO(rf'/home/model/od/yolov8_obb/v1/v1.5/200/best.pt')
        self.model_type_ = 'obb'  #obb normal
        self.batch_size_ = 1
        self.imgsz_ =  1920
        self.input_folder_ = input_folder
        self.output_folder_ = output_folder
        self.except_folder_ = except_folder
        self.label2name_dict, self.name2label_dict = self.get_classes()
        # self.save_class_  = [
        #                     self.name2label_dict['machine'],
        #                     self.name2label_dict['bus'],
        #                     self.name2label_dict['crane'],
        #                     self.name2label_dict['truck'],
        #                     ]          #是否需要保存特定类别的预测xml，为空的话则是对所有数据处理
        self.save_class_ = []
    def get_classes(self,):
        label2name_dict: dict = {k: v for k, v in enumerate(CLASSES)}
        name2label_dict = {v: k for k, v in label2name_dict.items()}
        return label2name_dict, name2label_dict
 
    def predict(self,source):
        results = self.model_.predict(
            imgsz=self.imgsz_,
            source=source,
            half=True,
            conf=CLASS_CONF_CUT,
            iou=CLASS_NMS_CUT,
            save_txt=True,
            save_conf=True
        )
        return results
    
    def has_save_class(self,predict_res):
        if(len(self.save_class_)==0):
            return True
        for index1, id1 in enumerate(predict_res.label_ids):
            if id1 in self.save_class_:
                return True
        return False
    
    # 批量处理预测结果
    def process_predictions(self, results):
        if self.model_type_ == 'obb':
            return DetectionResult(
                boxes=results.obb.xyxy.cpu().numpy().tolist(),
                scores=results.obb.conf.cpu().numpy().tolist(),
                label_ids=results.obb.cls.cpu().numpy().tolist(),
                coordinates = results.obb.xyxyxyxy.cpu().numpy().tolist()
            )  
        elif self.model_type_ == 'normal':
            return DetectionResult(
                boxes=list(results.boxes.xyxy.to('cpu').numpy()),
                scores=list(results.boxes.conf.to('cpu').numpy()),
                label_ids=list(results.boxes.cls.to('cpu').numpy())
            )
    
    
    def image_predict(self,image_name,final_input_folder,final_output_folder):
        file_id = image_name.split('.')[0]
        label_file = file_id + '.xml'

        label_path = os.path.join(final_output_folder, label_file)
        img_path = os.path.join(final_input_folder, image_name)
        if(not os.path.exists(img_path)):return 
        raw_img = cv2.imread(img_path)
        height, width, _ = raw_img.shape
        if self.imgsz_<height or self.imgsz_ < width:
            new_height = int(self.imgsz_ * height / width)
            resize_img = cv2.resize(raw_img, (self.imgsz_, new_height), interpolation=cv2.INTER_AREA)
            cutter = Cutter(img=resize_img, cut_size=self.imgsz_,
                            over_lap=OVER_LAP)
        else:
            cutter = Cutter(img=raw_img, cut_size=self.imgsz_,
                            over_lap=OVER_LAP)  
        annos = []
        if(cutter._need_cut):
            imgs = cutter.cut_img()
            if(len(imgs[0])>self.batch_size_):
                results_cut = []
                for size in range(0, len(imgs[0]), self.batch_size_):
                    batch_imgs = imgs[0][size:min(size+self.batch_size_, len(imgs[0]))]
                    batch_results = self.predict(batch_imgs)
                    results_cut.extend(batch_results)
            else:  
                results_cut = self.predict(imgs[0])
            # 小图
            for res in results_cut:
                anno =  self.process_predictions(res)
                annos.append(anno)
        # 原始预测
        results: y_result.Boxes = self.predict(raw_img)[0]

        # 标签合并
        # 大图
        raw_img_anno = self.process_predictions(results)

        predict_res = cutter.merge_img(annos, raw_img_anno)
        if(self.has_save_class(predict_res)):
            self.txt2xml(label_path, image_name, predict_res,height,width)
    
    def sort_points_clockwise(self,points):
        """
        按照顺时针方向排列四个点，从相对左上的点开始
        
        参数:
            points: 包含四个点坐标的列表，每个点是[x, y]形式
        
        返回:
            按顺时针排列的点列表
        """
        # 计算中心点
        center_x = sum(p[0] for p in points) / 4
        center_y = sum(p[1] for p in points) / 4
        
        # 计算每个点相对于中心点的角度
        def angle(point):
            x, y = point
            dx = x - center_x
            dy = y - center_y
            # 在图像坐标系中，y轴向下为正，所以角度计算需要调整
            # 我们希望顺时针方向角度增加
            return math.atan2(-dx, dy)  # 注意这里是-dx而不是dx
        
        # 按照角度排序（顺时针方向）
        sorted_points = sorted(points, key=angle)
        
        # 找到相对左上的点（x+y最小的点）
        top_left = min(points, key=lambda p: p[0] + p[1])
        
        # 找到排序后列表中相对左上点的位置
        start_idx = sorted_points.index(top_left)
        
        # 重新排列，从相对左上点开始
        ordered = []
        for i in range(4):
            ordered.append(sorted_points[(start_idx + i) % 4])
        
        return ordered
    
    
    def txt2xml(self, label_path, image_name, predict_res,h, w):
        # 创建根节点
        root = ET.Element("annotation")

        # 添加folder子元素
        folder = ET.SubElement(root, "folder")
        folder.text = "./"
        # 添加filename子元素
        filename = ET.SubElement(root, "filename")
        filename.text = image_name

        # 添加path子元素
        path = ET.SubElement(root, "path")
        path.text = './'+image_name

        # 添加source子元素
        source = ET.SubElement(root, "source")
        database = ET.SubElement(source, "database")
        database.text = "Unknown"

        # 添加size子元素
        size = ET.SubElement(root, "size")
        width = ET.SubElement(size, "width")
        width.text = str(w)
        height = ET.SubElement(size, "height")
        height.text = str(h)
        depth = ET.SubElement(size, "depth")
        depth.text = "3"

        # 添加segmented子元素
        segmented = ET.SubElement(root, "segmented")
        segmented.text = "0"
        rotation = 0
        if self.model_type_ == 'obb':
            for obj in zip(predict_res.label_ids,predict_res.coordinates):
                label_id,coordinate = obj[0],self.sort_points_clockwise(obj[1])     
                top_left_x = coordinate[0][0]  # 左上顶点
                top_left_y = coordinate[0][1]

                top_right_x = coordinate[1][0]  # 右上顶点
                top_right_y = coordinate[1][1]

                bottom_right_x = coordinate[2][0]  # 右下顶点
                bottom_right_y = coordinate[2][1]
                rad_angle = math.atan2(top_right_y-top_left_y, top_right_x-top_left_x)
                if abs(math.cos(rad_angle)) < 1e-9:
                    # 当除数为 0 时，直接使用坐标差值
                    w = top_right_x - top_left_x
                    h = bottom_right_y - top_right_y
                else:
                    w = (top_right_x - top_left_x) / math.cos(rad_angle)
                    h = (bottom_right_y - top_right_y) / math.cos(rad_angle)

                x_min = min([top_left_x, top_left_x + w])
                y_min = min([top_left_y, top_left_y + h])
                x_max = max([top_left_x, top_left_x + w])
                y_max = max([top_left_y, top_left_y + h])

                # 获取旋转角度
                box = [x_min, y_min, x_max, y_max]
                angle = int(rad_angle * (180 / math.pi))
                self.set_xml_object(box,root,obj[0],angle)
            
            
            
        elif self.model_type_ == 'normal':
            for obj in zip(predict_res.label_ids,predict_res.boxes):
                label_id,box = obj[0],obj[1]
                self.set_xml_object(box,root,label_id,angle)
            
        # 将 ElementTree 对象转换为字符串
        xml_str = ET.tostring(root, encoding='utf-8')
        # 使用 minidom 格式化 XML 字符串
        dom = parseString(xml_str)
        pretty_xml = dom.toprettyxml(indent="  ")

        # 创建 XML 文件并写入格式化后的内容
        with open(label_path, 'w', encoding='utf-8') as f:
            f.write(pretty_xml)

        print(predict_res)

    
    def set_xml_object(self,box,root,label_id,angle):
        object_elem = ET.SubElement(root, "object")
        name = ET.SubElement(object_elem, "name")
        name.text = CLASSES[int(label_id)]
        pose = ET.SubElement(object_elem, "pose")
        pose.text = "Unspecified"
        truncated = ET.SubElement(object_elem, "truncated")
        truncated.text = "0"
        difficult = ET.SubElement(object_elem, "difficult")
        difficult.text = "0"
        
        rotation = ET.SubElement(object_elem, "rotation")
        rotation.text = str(angle)
        
        bndbox = ET.SubElement(object_elem, "bndbox")
        xmin = ET.SubElement(bndbox, "xmin")
        xmin.text = str(box[0])
        ymin = ET.SubElement(bndbox, "ymin")
        ymin.text = str(box[1])
        xmax = ET.SubElement(bndbox, "xmax")
        xmax.text = str(box[2])
        ymax = ET.SubElement(bndbox, "ymax")
        ymax.text = str(box[3])
    
    def start(self):
        except_folder_list = []
        if(self.except_folder_): 
            except_folder_list= os.listdir(self.except_folder_)
        ind=0
        for folder_name in os.listdir(self.input_folder_):
            # if(folder_name not in ['yzc']):
            #     continue
            # final_input_folder = os.path.join(self.input_folder_,folder_name)
            # final_output_folder = os.path.join(self.output_folder_,folder_name)
            # make_dir(final_output_folder)
            # for image_name in os.listdir(final_input_folder):
            #     print(folder_name,image_name)
            #     self.image_predict(image_name,final_input_folder,final_output_folder)
            ind+=1
            if(len(except_folder_list)>0):
                if(folder_name not in except_folder_list):
                    print(ind,folder_name)
                    self.image_predict(folder_name,self.input_folder_,self.output_folder_)
            else:
                # if(folder_name!="167de389f864a599bf8e350faf87b345_frame_348.jpeg"):
                #     continue
                print(ind,folder_name)
                self.image_predict(folder_name,self.input_folder_,self.output_folder_)
        
        
        

# input_folder = '/mnt/nfs_105/dataset/abnormal_data_extract/20250328/need_label_data/raw/'
# output_folder ='/mnt/nfs_105/dataset/abnormal_data_extract/20250328/handle_label/raw/'

key = 'first_caiji_output'
key = 'second_caiji_output'
key = 'third_caiji_output'
key = 'yzc_caiji_output'
key = 'yzc_caiji_images'
key = 'first_caiji_images'
input_folder = rf'/mnt/nfs_105/dataset/add_data/{key}/raw'
output_folder =rf'/mnt/nfs_105/dataset/add_data/handle_label/{key}/raw'


input_folder = rf'/mnt/nfs_105/dataset/yx/20250728/images/'
output_folder =rf'/mnt/nfs_105/dataset/yx/20250728/xml/'

# input_folder = '/mnt/nfs_105/dataset/xn/video_images/raw/'
# output_folder = '/mnt/nfs_105/dataset/xn/handle_label/video_images_sec/raw/' 
# input_folder = '/mnt/nfs_105/dataset_new/yzc_video_crop/images_raw/'
# output_folder = '/mnt/nfs_105/dataset/labels_revise/yzc_video_crop/predict/' 
# except_folder = '/mnt/nfs_105/dataset_new/yzc_add_wire/enhance/'  #之前有些提前标注了
except_folder = ''
make_dir(output_folder)
P2X = Predict2xml(input_folder,output_folder, except_folder)        
P2X.start()