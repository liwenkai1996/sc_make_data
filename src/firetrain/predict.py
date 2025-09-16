import ultralytics.engine.results as y_result
import sys
sys.path.append('./src')
from config.common import CLASS_CONF_CUT,CLASS_NMS_CUT
from tools.cutter import DetectionResult
from ultralytics import YOLO
import os
import cv2
def predict(source):
        cut_size = 800
        model_path = r'/opt/users/lwk/sc_submit_handle/model/fireSmoke2/weights/best.pt'
        model = YOLO(model_path)
        results = model.predict(
            imgsz=cut_size,
            source=source,
            half=True,
            conf=CLASS_CONF_CUT,
            iou=CLASS_NMS_CUT,
            save_txt=True,
            save_conf=True
        )
        return results
    
def model_predict(raw_img):
    # 原始预测
    results: y_result.Boxes = predict(raw_img)[0]
    raw_img_anno = DetectionResult(
        boxes=list(results.boxes.xyxy.to('cpu').numpy()),
        scores=list(results.boxes.conf.to('cpu').numpy()),
        label_ids=list(results.boxes.cls.to('cpu').numpy())
    )
    return raw_img_anno


def save_labels_to_txt(file_name, raw_img_anno):
    with open(file_name, 'w') as f:
        for box, score, label_id in zip(raw_img_anno.boxes, raw_img_anno.scores, raw_img_anno.label_ids):
            line = f"{label_id} {score} {box[0]} {box[1]} {box[2]} {box[3]}  \n"
            f.write(line)


        
        
def file_predict(file_folder,save_folder):
    save_folder = os.path.join(save_folder,'predict')
    os.makedirs(save_folder, exist_ok=True)
    for file_name_with_extension in os.listdir(file_folder):
        source_img_file = os.path.join(file_folder,file_name_with_extension)
        print(file_name_with_extension)
        img = cv2.imread(source_img_file)
        raw_img_anno = model_predict(img)
        file_name = os.path.splitext(file_name_with_extension)[0]
        destination_file = os.path.join(save_folder,file_name+'.txt')
        save_labels_to_txt(destination_file,raw_img_anno)
        



file_folder = '/mnt/nfs_105/fire_smoke/fire_smoke/fire_smoke/fireImages/'
save_folder = '/mnt/nfs_105/fire_smoke/predict2/'
file_predict(file_folder,save_folder)