#单独处理火焰数据集进行训练
import os
import sys
sys.path.append('./src') 
from tools.cutter import Cutter
from tools.imgTools import *
import cv2
import shutil
from tools.convertTools import *
import xml.etree.ElementTree as ET
import random
from config.common import classes

def pad_image(img, target_size, fill_color):
    h, w, _ = img.shape
    padded_img = np.full((target_size, target_size, 3), fill_color, dtype=np.uint8)
    padded_img[:h, :w, :] = img

    return padded_img


def xml_process(label_path,yolo_root_path,img_output_path,img,img_name,w,h,cut_size,edge=30):
        file_name,file_suffix = os.path.splitext(img_name)[0],os.path.splitext(img_name)[1]
        if not os.path.exists(label_path):
            return
        try:  #剔除xml格式错误的
            tree = ET.parse(label_path)
            root = tree.getroot()
        except:
            return
        for ind,obj in enumerate(root.findall('object')):

            category = obj.find('name').text
            if(category not in classes):
                continue
            xmin = int(float(obj.find('bndbox/xmin').text))
            ymin = int(float(obj.find('bndbox/ymin').text))
            xmax = int(float(obj.find('bndbox/xmax').text))
            ymax = int(float(obj.find('bndbox/ymax').text))
            if(ymax<ymin or xmax<xmin):
                continue
            final_xmin = int(max(xmin-edge,0))
            final_xmax = int(min(xmax+edge,w))
            final_ymin = int(max(ymin-edge,0))
            final_ymax = int(min(ymax+edge,h))
            
            tran_xmin = max(0, xmin - final_xmin)
            tran_xmax = min(final_xmax - final_xmin, xmax - final_xmin)
            tran_ymin = max(0, ymin - final_ymin) 
            tran_ymax = min(final_ymax - final_ymin, ymax - final_ymin)
            box = [tran_xmin,tran_xmax,tran_ymin,tran_ymax]  
            
            # box = [0,xmax-xmin,0,ymax-ymin]  #不加边界
            
            
            fill_color = (114, 114, 144)
            # 抠出指定区域
            cropped_img = img[final_ymin:final_ymax, final_xmin:final_xmax]
            # cropped_img = img[ymin:ymax,xmin:xmax] #不加边界
            crop_h,crop_w = cropped_img.shape[0],cropped_img.shape[1]
            if(max(crop_h,crop_w)>cut_size):
                ratio = cut_size / max(crop_h,crop_w)
                box = [int(b*ratio) for b in box] 
                resized_img = cv2.resize(
                    img, (int(crop_w * ratio), int(crop_h * ratio)), interpolation=cv2.INTER_AREA)
                padded_img = pad_image(resized_img, cut_size, fill_color)  
            
            else:
                padded_img = pad_image(cropped_img, cut_size, fill_color)  
                
            bb = convert((cut_size, cut_size), box)
            cls_id = classes.index(category)
            label_path = os.path.join(yolo_root_path,file_name+'_'+str(ind)+'.txt')
            out_file = open(label_path, mode='w')  # 需要保存的txt格式文件路径
            out_file.write(str(cls_id) + " " +
                            " ".join([str(a) for a in bb]) + '\n')
        
            img_path = os.path.join(img_output_path,file_name+'_'+str(ind)+file_suffix)
            # 保存抠出的部分
            cv2.imwrite(img_path, padded_img)
            



def run(xml_root_path, yolo_root_path, img_input_path, img_output_path,cut_size,padding,is_cut):
    if not os.path.exists(xml_root_path) or not os.path.exists(img_input_path):
        print(f"{xml_root_path}: path is not exist")
        return
    for label_name in os.listdir(xml_root_path):

        print(f"process label_name: {label_name}")
        if label_name.find('small') >= 0:
            continue
        # if(label_name!='middle_(1539).xml'):continue
        file_id = label_name.split('.')[0]
        label_path = os.path.join(xml_root_path, label_name)  # xml_path
        label_output_path = os.path.join(
            yolo_root_path, file_id+'.txt')  # yolo_path
        # label对应的img复制到输出地址
        for img_name in os.listdir(img_input_path):
            if img_name.startswith(file_id):
                img_path = os.path.join(img_input_path, img_name)
                img = cv2.imread(img_path)

                h = img.shape[0]
                w = img.shape[1]
               
                if (h > cut_size or w > cut_size):  
                    if(is_cut):  #如果切图就按切图逻辑
                        cutter = Cutter(img=cv2.imread(img_path), cut_size=cut_size)
                        scale = cut_size / max(h, w)
                        resized_img = cv2.resize(
                            img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
                        if not cutter._need_cut:   #只有w，h都大于cut_size才需要切图，不需要切图直接按比例缩小  
                            # xml转yolo
                            convert_annotation(label_output_path, label_path, w, h)
                            save_img(os.path.join(
                                img_output_path, img_name), resized_img)
                        
                        else:
                            imgs, bounds, outer_w, outer_h = cutter.cut_img()
                            save_cut_flag = False   #是否有保存切图结果
                            for index, items in enumerate(zip(imgs, bounds)):
                                label_output_path = os.path.join(
                                    yolo_root_path, file_id+f'_{index}.txt')  # yolo_path

                                img_name_type = img_name.split('.')[-1]
                                img_cut_path = os.path.join(
                                    img_output_path, file_id+f'_{index}.{img_name_type}')

                                img, bound = items
                                bb_results = []
                                for _, _, b, cls_id in box_iter(label_path, w, h):
                                    # 原始坐标做切图坐标偏移
                                    b_new = [b[0], b[1], b[2], b[3]]
                                    if (cutter.needPadding):
                                        b_new = [b[0]+outer_w/2, b[1]+outer_w /
                                                2, b[2]+outer_h/2, b[3]+outer_h/2]
                                    if in_bound(b_new, bound):
                                        # 以bound为基再做坐标偏移
                                        b_bound = [b_new[0]-bound[0], b_new[1] -
                                                bound[0], b_new[2]-bound[2], b_new[3]-bound[2]]
                                        bb = convert((cut_size, cut_size), b_bound)
                                        bb_results.append((bb, cls_id))
                                        

                                if bb_results:
                                    with open(label_output_path, mode='w') as f:  # 需要保存的txt格式文件路径
                                        for bb, cls_id in bb_results:
                                            f.write(str(cls_id) + " " +
                                                    " ".join([str(a) for a in bb]) + '\n')
                                        save_img(img_cut_path, img)
                                        save_cut_flag = True
                            if(not save_cut_flag):  #如果一张切图结果都没保存，就将原图缩放  
                                convert_annotation(label_output_path, label_path, w, h)
                                save_img(os.path.join(
                                    img_output_path, img_name), resized_img)
                    else:  #不切图就将所有需要切图的图片的label提取出来再放入letterbox
                        # xml_process(label_path,yolo_root_path,img_output_path,img,img_name,w,h,cut_size)   #抠出标签实例
                        #不扣出实例
                        scale = cut_size / max(h, w)
                        resized_img = cv2.resize(
                            img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
                        convert_annotation(label_output_path, label_path, w, h)
                        save_img(os.path.join(img_output_path, img_name), resized_img)
                    
                else: #不需要切图
                    if(padding):
                        fill_color = (114, 114, 144)
                        padded_img = pad_image(img, cut_size, fill_color)  #右下边进行填充，不改变box位置
                        convert_annotation(label_output_path, label_path, cut_size, cut_size)
                        save_img(os.path.join(
                            img_output_path, img_name), padded_img)
                    else:
                        convert_annotation(label_output_path, label_path, w, h)
                        save_img(os.path.join(
                            img_output_path, img_name), img)

                break






def build(output_path):
    os.makedirs(
        os.path.join(output_path, 'sc_datasets'), exist_ok=True)
    os.makedirs(
        os.path.join(output_path, 'sc_datasets', 'val'), exist_ok=True)
    os.makedirs(
        os.path.join(output_path, 'sc_datasets', 'val', 'images'), exist_ok=True)
    os.makedirs(
        os.path.join(output_path, 'sc_datasets', 'val', 'labels'), exist_ok=True)

    os.makedirs(
        os.path.join(output_path, 'sc_datasets', 'train'), exist_ok=True)
    os.makedirs(
        os.path.join(output_path, 'sc_datasets', 'train', 'images'), exist_ok=True)
    os.makedirs(
        os.path.join(output_path, 'sc_datasets', 'train', 'labels'), exist_ok=True)

    os.makedirs(
        os.path.join(output_path, 'sc_datasets', 'test'), exist_ok=True)
    os.makedirs(
        os.path.join(output_path, 'sc_datasets', 'test', 'images'), exist_ok=True)
    os.makedirs(
        os.path.join(output_path, 'sc_datasets', 'test', 'labels'), exist_ok=True)
    train_rate = 95
    val_rate = 5
    ind = 0
    for doc2 in os.listdir(output_path):
        if doc2 == 'datasets':
            for img_file in os.listdir(os.path.join(output_path, doc2)):
                if ind>1000:
                    break
                ind+=1      
                print(img_file)
                file_id = img_file.split('.')[0]
                label_file = file_id + '.txt'
                num = random.randint(1, 100)
                if num <= train_rate:  # train set
                    num2 = random.randint(1, 100)
                    if num2 <= val_rate:
                        img_path = os.path.join(
                            output_path, 'sc_datasets', 'val', 'images')
                        label_path = os.path.join(
                            output_path, 'sc_datasets', 'val', 'labels')
                    else:
                        img_path = os.path.join(
                            output_path, 'sc_datasets', 'train', 'images')
                        label_path = os.path.join(
                            output_path, 'sc_datasets', 'train', 'labels')
                else:
                    img_path = os.path.join(
                        output_path, 'sc_datasets', 'test', 'images')
                    label_path = os.path.join(
                        output_path, 'sc_datasets', 'test', 'labels')
                    
                import cv2
                raw_img = cv2.imread(os.path.join(
                        output_path, doc2,img_file))    
                # 创建锐化核
                kernel_sharpening = np.array([[-1, -1, -1],
                                            [-1,  9, -1],
                                            [-1, -1, -1]])
                
                # 应用高斯模糊
                # raw_img = cv2.GaussianBlur(raw_img, (5, 5), 0)
                # 双边滤波
                raw_img = cv2.bilateralFilter(raw_img, 9, 75, 75)
                # # 非局部均值去噪
                # raw_img = cv2.fastNlMeansDenoisingColored(raw_img, None, 10, 10, 7, 21)

                # 应用锐化
                raw_img = cv2.filter2D(raw_img, -1, kernel_sharpening)    
                cv2.imwrite(os.path.join(img_path,img_file), raw_img)
                    
                # shutil.copy(os.path.join(output_path,
                #             'datasets', img_file), img_path)
                shutil.copy(os.path.join(output_path,
                            'labels', label_file), label_path)         
            
input_img_path = r'/mnt/nfs_105/fire_smoke/fire_smoke3/fire_smoke_batch1/datacluster/images'
input_label_path = r'/mnt/nfs_105/fire_smoke/fire_smoke3/fire_smoke_batch1/datacluster/labels'

output_path = r'/mnt/nfs_105/fire_smoke/fire_smoke_filter/output'
os.makedirs(output_path, exist_ok=True)

output_img_path = os.path.join(output_path,  'datasets')
output_label_path = os.path.join(output_path,  'labels')
os.makedirs(output_img_path, exist_ok=True)
os.makedirs(output_label_path, exist_ok=True)
cut_size =800
padding = True
is_cut = False
# run(input_label_path, output_label_path, input_img_path, output_img_path,cut_size,padding,is_cut)
build(output_path)



