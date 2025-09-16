import sys
sys.path.append('./src')  
import cv2
from pathlib import Path
import os
import numpy as np
from tools.imgTools import *
from config.common import *





# import fastdeploy as fd
# from fastdeploy.libs.fastdeploy_main.vision import DetectionResult


class DetectionResult:
    def __init__(self, boxes=None, scores=None, label_ids=None, coordinates=None) -> None:
        self.boxes = [] if not boxes else boxes  # xmin,ymin,xmax,ymax
        self.scores = [] if not scores else scores
        self.label_ids = [] if not label_ids else label_ids
        self.coordinates = [] if not coordinates else coordinates #x1,y1,x2,y2,x3,y3,x4,y4


class Cutter:
    def __init__(self, img, cut_size=IMG_SIZE, over_lap=OVER_LAP, need_padding=False):
        self._cut_size = cut_size
        self.needPadding = need_padding
        self._img = img
        self.src_size = self._img.shape[0], self._img.shape[1]
        self.is_letter = False
        print(f'src_size = {self.src_size}')
        # 原图padding到cut_size
        self._img_padding, self._outer_h, self._outer_w = self._get_padding()
        # cut计算
        if self._need_cut:
            self._n_h, self._cut_off_h, self._over_lap_h = self.get_cut_number(
                self._img_padding.shape[0], self._cut_size, offset=over_lap)
            self._n_w, self._cut_off_w, self._over_lap_w = self.get_cut_number(
                self._img_padding.shape[1], self._cut_size, offset=over_lap)
        else:
            self._n_h, self._n_w, self._cut_off_h, self._cut_off_w = 0, 0, 0, 0

        print(
            f'_img_padding shape = {self._img_padding.shape}, _n_h = {self._n_h}, _n_w = {self._n_w}, _outer_h = {self._outer_h}, _outer_w = {self._outer_w}')

        self._img_letterbox, (self._ratio_w, self._ratio_h), (self._dw, self._dh) = letterbox(
            self._img, cut_size, auto=False, stride=32,is_letter=self.is_letter)
        self._img_h, self._img_w, self._img_d = self._img.shape

    @property
    def img(self):
        return self._img.astype(np.uint8)

    @property
    def img_letterbox(self):
        return self._img_letterbox
    
    @property
    def img_padding(self):
        return self._img_padding

    @staticmethod
    def get_cut_number(length, x, offset=OVER_LAP):
        y = x * (1 - offset)
        raw_n = (length-y)/(x-y)
        if raw_n % 1 == 0:
            return int(raw_n), y, offset
        else:
            tmp_n = np.floor(raw_n)
            # 余量
            r = (x - y) * tmp_n + x - length
            y_add = r / tmp_n
            return int(tmp_n+1), y+y_add, (y+y_add)/x

    def get_resize_imgs(self, imgs):
        if MODEL_SIZE < IMG_SIZE:
            return np.array([cv2.resize(
                im, (MODEL_SIZE, MODEL_SIZE), interpolation=cv2.INTER_AREA) for im in imgs])
        else:
            return np.array(imgs)

    def _get_out_range(self, length):
        start_w = 0
        cnt = 0
        if self._cut_size > length:
            return 0, 0
        while True:
            end_w = start_w + self._cut_size
            if end_w > length:
                out_range = end_w - length
                return out_range, cnt + 1
            else:
                start_w += self._cut_size * self._over_lap_w
                cnt += 1

    def _get_padding(self):
        # 双边都大于cut_size，进行切图；
        # 单边小于cut_size，补短边到cut_size，进行切图；
        # 单边等于cut_size, 单边小于cut_size 不切图，补短边到cut_size
        # 双边小于cut_size，补双边到cut_size，不切图
        h, w = self.src_size

        if h < self._cut_size and w < self._cut_size:
            img, h_pad, w_pad = padding(self._img, self._cut_size)
            self._need_cut = False
        elif h < self._cut_size and w > self._cut_size:
            img, h_pad, w_pad = padding(self._img, (self._cut_size, w))
            self._need_cut = True  
        elif h > self._cut_size and w < self._cut_size:
            img, h_pad, w_pad = padding(self._img, (h, self._cut_size))
            self._need_cut = True
        elif (h < self._cut_size and w == self._cut_size) or (h == self._cut_size and w < self._cut_size):
            img, h_pad, w_pad = padding(self._img, (self._cut_size, w))
            self._need_cut = False
        else:
            img, h_pad, w_pad = self._img, 0, 0
            self._need_cut = True
        # n_h, n_w = tuple(
        #     np.ceil((img.shape[0]/self._cut_size, img.shape[1]/self._cut_size)))
        return img, h_pad, w_pad

    def cut_padding(self, img):
        if not self.needPadding:
            return img
        if not self._need_cut:
            return img

        # cut high
        padding_h = int(self._outer_h / 2)
        img = img[padding_h:-padding_h, :, :]

        # cut width
        padding_w = int(self._outer_w / 2)
        img = img[:, padding_w:-padding_w, :]
        return img

    def _cal_start_end(self, start_w, start_h):
        temp_end_h = start_h+self._cut_size
        temp_end_w = start_w+self._cut_size
        if not self.needPadding:
            if (start_h < self._img_h and temp_end_h > self._img_h):
                start_h = int(self._img_h - self._cut_size)
            if (start_w < self._img_w and temp_end_w > self._img_w):
                start_w = int(self._img_w - self._cut_size)
        return start_h, start_w

    def cut_img(self):
        result_imgs = []
        if (not self._need_cut):
            return result_imgs
        start_w, start_h = 0, 0
        for h in range(self._n_h):
            for w in range(self._n_w):
                # print(f"h={h} w={w} => {start_h}:{start_h + self._cut_size}, {start_w}:{start_w+self._cut_size}, :")
                # start_h, start_w = self._cal_start_end(start_w, start_h)
                end_h = start_h + self._cut_size
                end_w = start_w + self._cut_size
                tmp_img = self._img_padding[start_h:end_h, start_w:end_w, :]
                # print(tmp_img.shape)
                result_imgs.append(tmp_img.astype(np.uint8))
                start_w += int(self._cut_size*(1-self._over_lap_w))
                if (self._img_padding.shape[1] == end_w):
                    break  # edge break loop
            start_w = 0
            start_h += int(self._cut_size*(1-self._over_lap_h))
            if (self._img_padding.shape[0] == end_h):
                break

        return result_imgs

   
    def merge_img(self, annos: list, raw_img_anno: DetectionResult, class_score_thresh=CLASS_CONF_CUT, class_nms_thresh=CLASS_NMS_CUT):
        """合并图像检测结果并执行NMS后处理"""
        new_anno = DetectionResult()
        
        # 1. 处理原始大图的检测结果
        if raw_img_anno:
            self._process_raw_image_anno(raw_img_anno, new_anno)
        
        # 2. 处理分割图像的检测结果
        if annos:
            self._process_cut_images_anno(annos, new_anno)
        
        # 3. 执行NMS处理（应用于所有字段）
        boxes = new_anno.boxes
        if boxes:  # 确保有boxes才执行NMS
            scores = new_anno.scores
            label_ids = new_anno.label_ids
            
            # 按类别执行NMS
            nms_indices = self._get_nms_indices(boxes, scores, label_ids, class_score_thresh, class_nms_thresh)
            
            # 应用NMS结果到所有字段
            all_fields = get_fields(new_anno)
            for field in all_fields:
                field_values = getattr(new_anno, field, [])
                filtered_values = [field_values[i] for i in nms_indices] if(len(field_values)>0) else []
                setattr(new_anno, field, filtered_values)
        
        return new_anno

    def _process_raw_image_anno(self, raw_img_anno, new_anno):
        """处理原始大图的检测结果，还原尺寸"""
        merge_fields = get_fields(raw_img_anno)
        
        field_processors = {
            'boxes': lambda boxes: [self._restore_box_coordinates(box) for box in boxes]
        }
        
        for field in merge_fields:
            values = getattr(raw_img_anno, field, [])
            processed_values = field_processors.get(field, lambda x: list(x))(values)
            setattr(new_anno, field, processed_values)

    def _process_cut_images_anno(self, cp_annos, new_anno):
        """处理分割图像的检测结果，调整坐标偏移"""
        if not cp_annos:
            return
        
        example_anno = cp_annos[0]
        merge_fields = get_fields(example_anno)
        
        for field in merge_fields:
            if not hasattr(new_anno, field):
                setattr(new_anno, field, [])
        
        for i in range(len(cp_annos)):
            h_idx = i // self._n_w
            w_idx = i % self._n_w
            
            if h_idx >= self._n_h:
                break
                
            anno = cp_annos[i]
            start_w = w_idx * int(self._cut_size * (1 - self._over_lap_w))
            start_h = h_idx * int(self._cut_size * (1 - self._over_lap_h))
            
            for field in merge_fields:
                if field == 'boxes':
                    processed_boxes = [
                        [box[0] + start_w, box[1] + start_h,
                        box[2] + start_w, box[3] + start_h]
                        for box in getattr(anno, field, [])
                    ]
                    getattr(new_anno, field).extend(processed_boxes)
                else:
                    getattr(new_anno, field).extend(getattr(anno, field, []))



    def _get_nms_fields(self):
        """获取需要进行NMS处理的字段"""
        return ['boxes', 'scores', 'label_ids']

    def _restore_box_coordinates(self, box):
        """还原box坐标（处理letterbox/padding）"""
        if self.is_letter:  # letterbox
            x1 = (box[0] - self._dw) / self._ratio_w
            x2 = (box[2] - self._dw) / self._ratio_w
            y1 = (box[1] - self._dh) / self._ratio_h
            y2 = (box[3] - self._dh) / self._ratio_h
        else:  # padding
            x1 = box[0] / self._ratio_w
            x2 = box[2] / self._ratio_w
            y1 = box[1] / self._ratio_h
            y2 = box[3] / self._ratio_h
        
        return [max(0, x1), max(0, y1), max(0, x2), max(0, y2)]

    def _get_nms_indices(self, boxes, scores, label_ids, class_score_thresh, class_nms_thresh):
        """获取经过NMS筛选后的索引"""
        if not boxes:
            return []
        
        boxes_array = np.array(boxes, dtype=np.float32)
        scores_array = np.array(scores, dtype=np.float32)
        label_ids_array = np.array(label_ids, dtype=np.int32)
        
        nms_indices = []
        unique_labels = np.unique(label_ids_array)
        
        for label in unique_labels:
            label_mask = (label_ids_array == label)
            class_boxes = boxes_array[label_mask]
            class_scores = scores_array[label_mask]
            class_indices = np.where(label_mask)[0]
            
            if len(class_boxes) == 0:
                continue
                
            boxes_xywh = np.array([xyxy2xywh(box) for box in class_boxes], dtype=np.float32)
            
            class_name = CLASSES[int(label)]
            score_thresh = class_score_thresh
            nms_thresh = class_nms_thresh
            
            indices = cv2.dnn.NMSBoxes(boxes_xywh.tolist(), class_scores.tolist(), score_thresh, nms_thresh)
            nms_indices.extend([class_indices[i] for i in indices])
        
        return nms_indices