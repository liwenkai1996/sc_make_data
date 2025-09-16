import pandas as pd
import os
import ultralytics.engine.results as y_result
from ultralytics import YOLO
import cv2
import sys
sys.path.append('./src')
from config.common import CLASS_CONF_CUT, CLASS_NMS_CUT, OVER_LAP
from tools.convertTools import box_iter, calculate_iou
from tools.cutter import DetectionResult, Cutter
from tools.imgTools import save_img


"""
模型预测与标记数据对比，统计错误标记数
"""
img_root = r'/mnt/nfs_105/dataset/'
label_root = r'/mnt/nfs_105/dataset/handle_label/'
packages = ['gongdi', 'other', 'soda', 'visDrone', 'dianli', 'background']

model = YOLO(r'./src/model/best.pt')

batch_size = 20
def predict(source):
    results = model.predict(
        imgsz=960,
        source=source,
        half=True,
        conf=CLASS_CONF_CUT,
        iou=CLASS_NMS_CUT,
        save_txt=True,
        save_conf=True
    )
    return results


file_suffix = 'raw'
dataframes = []
with pd.ExcelWriter('/opt/users/lwk/sc_submit_handle/resCsv/res.xlsx') as writer:
    for package in packages:
        datas = []
        for img_file in os.listdir(os.path.join(img_root, package, file_suffix)):
            print(img_file)
            file_id = img_file.split('.')[0]
            label_file = file_id + '.xml'
            if label_file not in set(os.listdir(os.path.join(label_root, package, file_suffix))):
                continue
            label_path = os.path.join(
                label_root, package, file_suffix,  label_file)

            img_path = os.path.join(img_root, package, file_suffix, img_file)
            raw_img = cv2.imread(img_path)
            cutter = Cutter(raw_img, cut_size=960, over_lap=OVER_LAP)
            imgs = cutter.cut_img()
            # 原始预测
            results: y_result.Boxes = predict(raw_img)[0]
            # check
            # annotated_frame = results.plot()
            # cv2.imwrite(fr'D:\Workspace\createDatasets\code\submit_handle\resImg\raw_res.jpg', annotated_frame)
            # 切图预测
            
            if(len(imgs[0])>batch_size):
                results_cut = []
                for size in range(0, len(imgs[0]), batch_size):
                    batch_imgs = imgs[0][size:min(size+batch_size, len(imgs[0]))]
                    batch_results = predict(batch_imgs)
                    results_cut.extend(batch_results)
            else:  
                results_cut = predict(imgs[0])
            # check
            # for index, res in enumerate(results_cut):
            #     annotated_frame = res.plot()
            #     cv2.imwrite(fr'D:\Workspace\createDatasets\code\submit_handle\resImg\res_{index}.jpg', annotated_frame)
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
            # check
            # for label_id, box in zip(final_res.label_ids, final_res.boxes):
            #     left, top, right, bottom = map(
            #         int, [box[0], box[1], box[2], box[3]])
            #     color = (0, 255, 0)  # 绿色
            #     thickness = 2
            #     raw_img = cv2.rectangle(
            #         raw_img, (left, top), (right, bottom), color, thickness)

            # save_img(
            #     r'D:\Workspace\createDatasets\code\submit_handle\resImg\final.jpg', raw_img)

            # 比较标签
            # 指标项
            xml_cnt = 0  # 原始标签数
            p_cnt = len(final_res.boxes)  # 预测标签数
            intersect_cnt = 0
            correct_cnt = 0
            error_cnt = 0
            erros_list = []
            matched_list = set([])
            h = raw_img.shape[0]
            w = raw_img.shape[1]
            for w, h, b_xml, cls_xml in box_iter(label_path, w, h):
                xml_cnt += 1
                # b_xml xmin xmax ymin ymax
                left_xml, top_xml, right_xml, bottom_xml = map(
                    int, [b_xml[0], b_xml[2], b_xml[1], b_xml[3]])
                flag_xml = f'{(cls_xml, b_xml[0], b_xml[2], b_xml[1], b_xml[3])}'
                cls_xml = int(cls_xml)

                for b_p, cls_p in zip(final_res.boxes, final_res.label_ids):
                    flag = str(cls_p) + str(b_p)
                    if flag in matched_list:
                        continue
                    # b_p left, top, right, bottom
                    iou = calculate_iou(
                        (left_xml, top_xml, right_xml, bottom_xml),
                        (b_p[0], b_p[1], b_p[2], b_p[3])
                    )
                    if iou > 0.5:  # match
                        intersect_cnt += 1
                        matched_list.add(flag)
                        if cls_xml == int(cls_p):  # correct
                            correct_cnt += 1
                            break
                        else:  # wrong
                            error_cnt += 1
                            erros_list.append(flag_xml)
                            break

            print(f'xml_cnt = {xml_cnt}, p_cnt = {p_cnt}')

            data = {
                'package': package,
                'file_id': file_id,
                'xml_cnt': xml_cnt,
                'p_cnt': p_cnt,
                'intersect_cnt': intersect_cnt,
                'correct_cnt': correct_cnt,
                'error_cnt': error_cnt,
                'erros_list': erros_list
            }

            datas.append(data)

        df = pd.DataFrame(datas)
        df.to_excel(writer, sheet_name=package, index=False)
