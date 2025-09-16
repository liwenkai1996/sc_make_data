#处理火焰数据集
#删除高且宽小于400像素的数据
#利用模型预测，删除数据集中有人的图片
import shutil
import os
import numpy as np
import cv2
import xml.etree.ElementTree as ET
from ultralytics import YOLO
import ultralytics.engine.results as y_result
import sys
sys.path.append('./src')
from tools.fileTools import make_dir
from config.common import CLASS_CONF_CUT,CLASS_NMS_CUT,OVER_LAP
from tools.cutter import DetectionResult,Cutter
class FireSmoke:
    def __init__(self, input_label_folder, input_img_folder,  output_label_folder, output_img_folder,model_path):
        self.input_label_folder_ = input_label_folder
        self.input_img_folder_ = input_img_folder
        self.output_label_folder_ = output_label_folder
        self.output_img_folder_ = output_img_folder
        self.model_path_ = model_path
        self.model_ = YOLO(self.model_path_)
        self.edge_ = 400
        self.batch_size_ = 20
        self.human_class_ = [1.0,2.0,3.0,4.0] #人的相关类别，分别对应ground，head，helmet，offground
    def start(self):
        make_dir(self.output_img_folder_)
        make_dir(self.output_label_folder_)
        print(self.output_img_folder_)
        for file_name_with_extension in os.listdir(self.input_img_folder_):
            print(file_name_with_extension)
            file_name = os.path.splitext(file_name_with_extension)[0]
            label_name_with_extension = file_name + '.xml'
            source_label_file = os.path.join(
                self.input_label_folder_, label_name_with_extension)
            source_img_file = os.path.join(
                self.input_img_folder_, file_name_with_extension)
            img = cv2.imread(source_img_file)
            height, width, _ = img.shape
            if not os.path.exists(source_label_file) or not os.path.exists(source_img_file):
                continue
            if(max(height,width)<self.edge_):
                continue
            final_res = self.model_predict(img)
            if any(c in final_res.label_ids for c in self.human_class_):
                continue
            destination_label_file = os.path.join(
                self.output_label_folder_, label_name_with_extension)
            destination_img_file = os.path.join(
                self.output_img_folder_, file_name_with_extension)
            shutil.copyfile(source_label_file, destination_label_file)
            shutil.copyfile(source_img_file, destination_img_file)
    def predict(self,source):
        
        results = self.model_.predict(
            imgsz=960,
            source=source,
            half=True,
            conf=CLASS_CONF_CUT,
            iou=CLASS_NMS_CUT,
            save_txt=True,
            save_conf=True
        )
        return results
    
    def model_predict(self,raw_img):
        cutter = Cutter(raw_img, cut_size=960, over_lap=OVER_LAP)
        imgs = cutter.cut_img()
        # 原始预测
        results: y_result.Boxes = self.predict(raw_img)[0]
       
        # 切图预测
        if(len(imgs[0])>self.batch_size_):
            results_cut = []
            for size in range(0, len(imgs[0]), self.batch_size_):
                batch_imgs = imgs[0][size:min(size+self.batch_size_, len(imgs[0]))]
                batch_results = self.predict(batch_imgs)
                results_cut.extend(batch_results)
        else:  
            results_cut = self.predict(imgs[0])
        # 标签合并
        # 大图
        raw_img_anno = DetectionResult(
            boxes=list(results.boxes.xyxy.to('cpu').numpy()),
            scores=list(results.boxes.conf.to('cpu').numpy()),
            label_ids=list(results.boxes.cls.to('cpu').numpy())
        )
        # 小图
        annos = []
        for res in results_cut:
            anno = DetectionResult(
                boxes=list(res.boxes.xyxy.to('cpu').numpy()),
                scores=list(res.boxes.conf.to('cpu').numpy()),
                label_ids=list(res.boxes.cls.to('cpu').numpy())
            )
            annos.append(anno)

        final_res = cutter.merge_img(annos, raw_img_anno)
        return final_res
        

# input_label_folder = '/mnt/nfs_105/dataset_new/handle_label/fireSmoke/raw/'
# input_img_folder = '/mnt/nfs_105/dataset_new/fireSmoke/raw/'
# output_label_folder ='/mnt/nfs_105/dataset_new/handle_label/fireSmoke/delete/'
# output_img_folder = '/mnt/nfs_105/dataset_new/fireSmoke/delete/'
# model_path = ''./src'/model/best.pt'



input_label_folder = '/mnt/nfs_105/fire_smoke/fire_smoke_filter/labels/'
input_img_folder = '/mnt/nfs_105/fire_smoke/fire_smoke_filter/images/'
output_label_folder ='/mnt/nfs_105/fire_smoke/fire_smoke_nohuman/labels/delete'
output_img_folder = '/mnt/nfs_105/fire_smoke/fire_smoke_nohuman/images/delete'

input_label_folder = '/mnt/nfs_105/fire_smoke/fire_smoke_filter/labels/'
input_img_folder = '/mnt/nfs_105/fire_smoke/test/imgs/'
output_label_folder ='/mnt/nfs_105/fire_smoke/test/labels'
output_img_folder = '/mnt/nfs_105/fire_smoke/test/labels'



model_path = ''./src'/model/best.pt'
FS = FireSmoke(input_label_folder, input_img_folder,  output_label_folder, output_img_folder,model_path)
FS.start()

