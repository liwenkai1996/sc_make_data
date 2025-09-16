import sys
sys.path.append('/opt/users/lwk/sc_submit_handle/src')
from tools.convertTools import *
import cv2
from tools.imgTools import *
from tools.cutter import *
from config.common import *
import ultralytics.engine.results as y_result
from ultralytics import YOLO


package = 'dianli'
file_id = 'cde54dea_2fa9_4480_a4fc_fc11ef9f75b4'


def label_root(
    x, y): return fr'D:\Workspace\createDatasets\raw_datasets\annoSubmit\handle_label\{x}\{y}.xml'


def img_root(
    x, y): return fr'D:\Workspace\createDatasets\raw_datasets\annoSubmit\{x}\images\{y}.jpg'


model = YOLO(r'd:\Workspace\DL\yolov8\submit_sc_remote111\best.pt')

conf = 0.2
iou = 0.2


def predict(source):
    results = model.predict(
        imgsz=960,
        source=source,
        half=False,
        conf=conf,
        iou=iou,
        save_txt=True,
        save_conf=True
    )
    return results

# # xml check
# lines = []
# for w, h, b, cls_id in box_iter(label_root(package, file_id)):
#     line = f'{cls_id} {b[0]} {b[1]} {b[2]} {b[3]}'
#     lines.append(line)

# save_img(r'D:\Workspace\createDatasets\code\submit_handle\resImg\xml.jpg', show_annos(img_root(package, file_id), lines, type='xxyy'))


# model check
# raw_img = cv2.imread(img_root(package, file_id))
raw_img = cv2.imread(
    r"D:\Workspace\createDatasets\raw_datasets\annoSubmit\visDrone\images\0000137_02372_d_0000164.jpg")
cutter = Cutter(raw_img, cut_size=960, over_lap=OVER_LAP)
imgs = cutter.cut_img()
# 原始预测
results: y_result.Boxes = predict(cutter.img)[0]
save_img(r'D:\Workspace\createDatasets\code\submit_handle\testImg\raw.jpg', cutter.img)
for idx, im in enumerate(imgs):
    save_img(
        fr'D:\Workspace\createDatasets\code\submit_handle\testImg\{idx}.jpg', im)
# check
annotated_frame = results.plot()
cv2.imwrite(
    fr'D:\Workspace\createDatasets\code\submit_handle\resImg\raw_res.jpg', annotated_frame)
# 切图预测
results_cut = predict(imgs)
# check
for index, res in enumerate(results_cut):
    annotated_frame = res.plot()
    cv2.imwrite(
        fr'D:\Workspace\createDatasets\code\submit_handle\resImg\res_{index}.jpg', annotated_frame)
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

final_res = cutter.merge_img(
    annos, raw_img_anno, score_thresh=conf, nms_thresh=iou)
for label_id, box, score in zip(final_res.label_ids, final_res.boxes, final_res.scores):
    left, top, right, bottom = map(int, [box[0], box[1], box[2], box[3]])
    color = (0, 255, 0)  # 绿色
    thickness = 2
    label = f"{classes[int(label_id)]}_{score:.2f}"
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.5
    font_thickness = 1
    label_size, _ = cv2.getTextSize(label, font, font_scale, font_thickness)
    label_x = right
    label_y = top + int((bottom - top)/2)
    res_img = cv2.putText(raw_img, label, (label_x, label_y),
                          font, font_scale, color, font_thickness)
    res_img = cv2.rectangle(res_img, (left, top),
                            (right, bottom), color, thickness)

save_img(r'D:\Workspace\createDatasets\code\submit_handle\resImg\model.jpg', res_img)
