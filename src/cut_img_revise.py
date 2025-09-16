# 数据处理环节
# 数据类别
# visDrone
# gongdi
# soda
# dianli done
# other done
# background

# 需要切图的数据：
# visDrone
# gongdi
# soda
# background
# 切图步骤见run_cut
import os


from tools.cutter import *
from tools.imgTools import *
from config.common import *
import cv2
import shutil
from tools.convertTools import *
import xml.etree.ElementTree as ET
from multiprocessing import Pool
import numpy as np

#增加切图逻辑处理，还需验证
def run(xml_root_path, yolo_root_path, img_input_path, img_output_path,pool_size):
    if not os.path.exists(xml_root_path) or not os.path.exists(img_input_path):
        print(f"{xml_root_path}: path is not exist")
        return
    
    pool = Pool(pool_size)
    files = os.listdir(xml_root_path)
    pool.starmap(run_process, [(xml_root_path, yolo_root_path, img_input_path, img_output_path, label_name) for label_name in files])
    pool.close()
    pool.join()

def run_cut(xml_root_path, yolo_root_path, img_input_path, img_output_path, pool_size, cut_size=cut_size, min_pix=20):
    if not os.path.exists(xml_root_path) or not os.path.exists(img_input_path):
        print(f"{xml_root_path} path is not exist")
        return
    
    pool = Pool(pool_size)
    files = os.listdir(img_input_path)
    pool.starmap(run_cut_process, [(xml_root_path, yolo_root_path, img_input_path, img_output_path, cut_size,img_name, min_pix) for img_name in files])
    pool.close()
    pool.join()

# 切纯背景图，只有背景，没有txt，直接生成空名称对应的空txt
def run_cut_background(xml_root_path, yolo_root_path, img_input_path, img_output_path, pool_size, cut_size=cut_size):
    if not os.path.exists(img_input_path):
        print(f"{img_input_path} path is not exist")
        return
    pool = Pool(pool_size)
    files = os.listdir(img_input_path)
    pool.starmap(run_cut_background_process, [(xml_root_path, yolo_root_path, img_input_path, img_output_path,img_name) for img_name in files])
    pool.close()
    pool.join()

def pad_image(img, target_size, fill_color):
    h, w, _ = img.shape
    padded_img = np.full((target_size, target_size, 3), fill_color, dtype=np.uint8)
    padded_img[:h, :w, :] = img

    return padded_img

def run_process(xml_root_path, yolo_root_path, img_input_path, img_output_path,label_name):
    print(f"process label_name: {label_name}")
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
            
            if (h > cut_size or w > cut_size):  # 原图大于cut_size，直接按比例缩小
                scale = cut_size / max(h, w)
                resized_img = cv2.resize(
                    img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
                    # xml转yolo
                convert_annotation(label_output_path, label_path, w, h)
                save_img(os.path.join(
                    img_output_path, img_name), resized_img)
            else:
                
                fill_color = (114, 114, 144)
                padded_img = pad_image(img, cut_size, fill_color)  #右下边进行填充，不改变box位置
                convert_annotation(label_output_path, label_path, cut_size, cut_size)
                save_img(os.path.join(
                    img_output_path, img_name), padded_img)

            return 

def run_cut_process(xml_root_path, yolo_root_path, img_input_path, img_output_path, cut_size,img_name, min_pix):
    try:
        print(f"process img_name: {img_name}")
        only_cut_img = False #是否只要切图
        only_select_label = False  #是否要筛选固定的label
        if only_cut_img:
            min_pix=10000
            overlap_threshold = 0.95
        else:
            overlap_threshold = 0.4
        file_id = img_name.split('.')[0]
        img_path = os.path.join(img_input_path, img_name)
        raw_img = cv2.imread(img_path)
        raw_h,raw_w = raw_img.shape[0], raw_img.shape[1]
        if(max(raw_h,raw_w)>cut_size and min(raw_h,raw_w)<cut_size):  #cutsize介于短边和长边之间，将短边补齐至cutsize
            fill_color = (114, 114, 144)
            if raw_h < raw_w:
                diff = cut_size - raw_h
                bottom = diff
                raw_img = cv2.copyMakeBorder(raw_img, 0, bottom, 0, 0, cv2.BORDER_CONSTANT, value=fill_color)
            else:
                diff = cut_size - raw_w
                right = diff
                raw_img = cv2.copyMakeBorder(raw_img, 0, 0, 0, right, cv2.BORDER_CONSTANT, value=fill_color)


        cutter = Cutter(raw_img, cut_size=cut_size)
        imgs, bounds, outer_w, outer_h = cutter.cut_img()
        # # 续传
        # if file_id+'.txt' in os.listdir(yolo_root_path):
        #     # print('continue')
        #     continue

        label_name = file_id + '.xml'
        label_path = os.path.join(xml_root_path, label_name)  # xml_path
        label_output_path = os.path.join(
            yolo_root_path, file_id+'.txt')  # yolo_path

        # # 1若原图小于cut_size*cut_size，则直接输出原图
        if not cutter._need_cut:
            if not only_cut_img:   #只有切图 原图不处理
                img = cv2.imread(img_path)
                save_img(os.path.join(img_output_path, img_name), img)
                h = img.shape[0]
                w = img.shape[1]
                convert_annotation(label_output_path, label_path, w, h)
            return
        # 2若大于cut_size*cut_size，则：
        # 2.1、所有框体按letterbox，和原图的比例尺寸缩放
        raw_img = cv2.imread(img_path)
        _, ratio, _ = letterbox(raw_img, new_shape=(
            cut_size, cut_size), auto=False)
        h = raw_img.shape[0]
        w = raw_img.shape[1]
        # 2.2、不包含20*20框体的图片都不需要切,直接输出原图及原始标注
        do_cut = False
        for w, h, b, cls_id in box_iter(label_path, w, h):
            box_w = abs(b[0]-b[1]) * ratio[0]
            box_h = abs(b[2]-b[3]) * ratio[1]
            if box_w < min_pix or box_h < min_pix:
                do_cut = True
                break

        if not do_cut:
            if not only_cut_img:  #只有切图 原图不处理
                if (h > cut_size or w > cut_size):  # 原图大于cut_size，直接按比例缩小
                    scale = cut_size / max(h, w)
                    resized_img = cv2.resize(
                        raw_img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)

                    save_img(os.path.join(
                        img_output_path, img_name), resized_img)
                else:
                    save_img(os.path.join(img_output_path, img_name), raw_img)

                convert_annotation(label_output_path, label_path, w, h)
            return
        # 2.3、包含20*20框体的图片，按cut_size*cut_size切分，并做坐标转换，且剔除大于cut_size*cut_size的目标，输出小图
        cropped_areas = set()
        allowed_classes = {2, 3, 5, 6}  #头，头盔，反光衣，安全带
        for index, items in enumerate(zip(imgs, bounds)):
            label_output_path = os.path.join(
                yolo_root_path, file_id+f'_{index}.txt')  # yolo_path

            img_name_type = img_name.split('.')[-1]
            img_cut_path = os.path.join(
                img_output_path, file_id+f'_{index}.{img_name_type}')

            img, bound = items
            img_w,img_h = img.shape[0],img.shape[1]
            bb_results = []
            for _, _, b, cls_id in box_iter(label_path, w, h):
                # 原始坐标做切图坐标偏移
                b_new = [b[0], b[1], b[2], b[3]]  #xmin，xmax，ymin，ymax
                if (cutter.needPadding):
                    b_new = [int(b[0]+outer_w/2), int(b[1]+outer_w /
                                2), int(b[2]+outer_h/2), int(b[3]+outer_h/2)]
                if in_bound(b_new, bound):  #目标被区域包含
                    # 以bound为基再做坐标偏移
                    b_bound = [int(b_new[0]-bound[0]), int(b_new[1] -
                                bound[0]), int(b_new[2]-bound[2]), int(b_new[3]-bound[2])]
                    
                    #是否切图边界包含物体
                    regions = get_boundary_region(b_bound,img_w,img_h,1-OVER_LAP)  
                    if len(regions)>0:    #这个b_bound在边界区域 
                        boundary = int(img_w * (1-OVER_LAP))  #边界大小
                        has_mosaic=False             
                        for region in regions:
                            if region == "left":
                                left, top, right, bottom = bound[0]-img_w//2,bound[2],bound[0] + img_w//2,bound[3]
                                m_left,m_top, m_right, m_bottom = bound[0]-boundary,bound[2],bound[0] + boundary,bound[3]
                            if region == "right":
                                left, top, right, bottom = bound[1]-img_w//2,bound[2],bound[1] + img_w//2,bound[3]
                                m_left,m_top, m_right, m_bottom = bound[1]-boundary,bound[2],bound[1] + boundary,bound[3]
                            if region == "top":
                                left, top, right, bottom = bound[0],bound[2]-img_w//2,bound[1],bound[2]+ img_w//2
                                m_left,m_top, m_right, m_bottom = bound[0],bound[2]-boundary,bound[1] ,bound[2]+ boundary
                            if region == "bottom":
                                left, top, right, bottom = bound[0],bound[3]-img_w//2,bound[1],bound[3] + img_w//2
                                m_left,m_top, m_right, m_bottom = bound[0],bound[3]-boundary,bound[1] ,bound[3] + boundary
                            # 检查是否有坐标小于0或超出图像边界
                            if left < 0 or top < 0 or right > raw_w or bottom > raw_h:
                                continue   
                            crop_key = (left, top, right, bottom, m_left,m_top, m_right, m_bottom)
                            # if crop_key not in cropped_areas:
                            cropped_areas.add(crop_key)
                            img = gaussian_mosaic(img, b_bound[0], b_bound[2], b_bound[1], b_bound[3])  #将边界区域的框体变成马赛克
                            has_mosaic=True
                        if not has_mosaic:
                            bb = convert((cut_size, cut_size), b_bound)
                            bb_results.append((bb, cls_id))  
                    else:  #否则添加b_bound
                        bb = convert((cut_size, cut_size), b_bound)
                        bb_results.append((bb, cls_id))

            if only_select_label:  #是否挑选指定label
                label_list = [21,22,24]
                save_flag = False
                for bb, cls_id in bb_results: 
                    if cls_id in label_list:
                        save_flag = True
                        break
                if bb_results and save_flag:
                    with open(label_output_path, mode='w') as f:  # 需要保存的txt格式文件路径
                        for bb, cls_id in bb_results:
                            f.write(str(cls_id) + " " +
                                    " ".join([str(a) for a in bb]) + '\n')
                        save_img(img_cut_path, img)
            elif not only_select_label:
                if bb_results:
                    all_bb_classes = {cls_id for _, cls_id in bb_results}
                    if all_bb_classes.issubset(allowed_classes) and not (all_bb_classes - allowed_classes):
                        print("切图所有类别都在允许的集合中，不保存文件。")
                    else:
                        with open(label_output_path, mode='w') as f:  # 需要保存的txt格式文件路径
                            for bb, cls_id in bb_results:
                                f.write(str(cls_id) + " " +
                                        " ".join([str(a) for a in bb]) + '\n')
                            save_img(img_cut_path, img)

        
        #2.4 处理边界区域的切片图片 ,在中心区域的标签保留，不在的在图片上做马赛克
        for border_ind, items in enumerate(cropped_areas):
            left, top, right, bottom, m_left,m_top, m_right, m_bottom = items
            label_cut_border_path = os.path.join(
                yolo_root_path, file_id+f'_border_{border_ind}.txt')  # yolo_path

            img_name_type = img_name.split('.')[-1]
            img_cut_border_path = os.path.join(
                img_output_path, file_id+f'_border_{border_ind}.{img_name_type}')
            bb_cut_results = []
             # Crop image
            cropped_img = np.copy(raw_img[top:bottom,left:right,:])
            
            # Process bounding boxes
            for _, _, b, cls_id in box_iter(label_path, w, h):
                bx1, bx2,by1, by2 = b
                 # 是否和提取的图片区域有交集
                intersection = compute_intersection(left, top, right, bottom, bx1, by1, bx2, by2)
                if intersection:
                    ix_left, iy_top, ix_right, iy_bottom = intersection

                    # 是否和中心区域有交集
                    marked_intersection = compute_intersection(ix_left, iy_top, ix_right, iy_bottom, m_left, m_top, m_right, m_bottom)
                    if marked_intersection: 
                        mix_left, miy_top, mix_right, miy_bottom = marked_intersection
                        marked_ratio = compute_ratio(bx1, by1, bx2, by2,mix_left, miy_top, mix_right, miy_bottom)
                        #即使有交集也保证交集比例大于一定值，否则打上马赛克
                        if marked_ratio>0.3:
                            b_cut_bound = [ix_left - left,  ix_right - left,iy_top - top, iy_bottom - top]
                            bb_cut = convert((cut_size, cut_size), b_cut_bound)
                            bb_cut_results.append((bb_cut, cls_id))
                        else:
                            ix_left, iy_top, ix_right, iy_bottom = (ix_left - left, iy_top - top, ix_right - left, iy_bottom - top)
                            cropped_img = gaussian_mosaic(cropped_img, ix_left, iy_top, ix_right, iy_bottom)
                    else:
                        # 没有交集直接打上马赛克
                        ix_left, iy_top, ix_right, iy_bottom = (ix_left - left, iy_top - top, ix_right - left, iy_bottom - top)
                        cropped_img = gaussian_mosaic(cropped_img, ix_left, iy_top, ix_right, iy_bottom)
            
            if bb_cut_results:
                all_bb_cut_classes = {cls_id for _, cls_id in bb_cut_results}
                # 检查是否只包含允许的类别
                if all_bb_cut_classes.issubset(allowed_classes) and not (all_bb_cut_classes - allowed_classes):
                    print("提取图所有类别都在允许的集合中，不保存文件。")
                else:
                    with open(label_cut_border_path, mode='w') as f:  # 需要保存的txt格式文件路径
                        for bb, cls_id in bb_cut_results:
                            f.write(str(cls_id) + " " +
                                    " ".join([str(a) for a in bb]) + '\n')
                        save_img(img_cut_border_path, cropped_img)
        
        # 2.5、剔除小于20*20的目标，做全图输出
        if not only_cut_img:  #只有切图 原图不处理
            label_output_path = os.path.join(
                yolo_root_path, file_id+'.txt')  # yolo_path

            bb_results = []
            for w, h, b, cls_id in box_iter(label_path, w, h):
                # 过滤小目标
                box_w = abs(b[0]-b[1]) * ratio[0]
                box_h = abs(b[2]-b[3]) * ratio[1]
                if box_w < 5 or box_h < 5:
                    continue
                bb = convert((w, h), b)
                bb_results.append((bb, cls_id))
            if bb_results:
                with open(label_output_path, mode='w') as f:  # 需要保存的txt格式文件路径
                    for bb, cls_id in bb_results:
                        f.write(str(cls_id) + " " +
                                " ".join([str(a) for a in bb]) + '\n')
                    if (h > cut_size or w > cut_size):  # 原图大于cut_size，直接按比例缩小
                        scale = cut_size / max(h, w)
                        resized_img = cv2.resize(
                            raw_img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)

                        save_img(os.path.join(
                            img_output_path, img_name), resized_img)
                    else:
                        save_img(os.path.join(
                            img_output_path, img_name), raw_img)
    except Exception as e:
        print(e)
        print(file_id)
        return 

def run_cut_background_process(xml_root_path, yolo_root_path, img_input_path, img_output_path,img_name):
    print(f"process img_name: {img_name}")
    try:
        file_id = img_name.split('.')[0]
        img_path = os.path.join(img_input_path, img_name)
        raw_img = cv2.imread(img_path)
        h = raw_img.shape[0]
        w = raw_img.shape[1]

        cutter = Cutter(img=raw_img, cut_size=cut_size)
        imgs, bounds, outer_w, outer_h = cutter.cut_img()

        label_name = file_id + '.xml'
        label_path = os.path.join(xml_root_path, label_name)  # xml_path
        label_output_path = os.path.join(
            yolo_root_path, file_id+'.txt')  # yolo_path
        if not cutter._need_cut:
            save_img(os.path.join(
                img_output_path, img_name), raw_img)
            open(label_output_path, 'a').close()
            return
        else:
            for index, img in enumerate(imgs):
                label_cut_path = os.path.join(
                    yolo_root_path, file_id+f'_{index}.txt')  # yolo_path

                img_name_type = img_name.split('.')[-1]
                img_cut_path = os.path.join(
                    img_output_path, file_id+f'_{index}.{img_name_type}')
                open(label_cut_path, 'a').close()
                save_img(img_cut_path, img)
            if (h > cut_size or w > cut_size):  # 原图大于cut_size，直接按比例缩小
                scale = cut_size / max(h, w)
                resized_img = cv2.resize(
                    raw_img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
                save_img(os.path.join(
                    img_output_path, img_name), resized_img)
            else:
                save_img(os.path.join(
                    img_output_path, img_name), raw_img)
            open(label_output_path, 'a').close()

    except Exception as e:
        print(e)
        print(file_id)
        return



def build_dataset(input_img_path,output_img_path,pool_size,type):
    #dataset_new处理数据集对应关系和处理流程
    run_dict = {
        # 'soda':[['soda','brenner','delete',1],['soda','enhance_process','enhance_process',1]],
        # 'visDrone':[['visDrone','raw','delete',1],['visDrone','enhance_process','enhance_process',1]],
        # 'perDrone':[['perDrone','raw','delete',0],['perDrone','enhance_process','enhance_process',0]],
        # 'other':[['other','raw','delete',1],['other','enhance_process','enhance_process',1]],
        # 'dianli':[['dianli','raw','delete',0],['dianli','enhance_process','enhance_process',0]],
        # 'background': [['background','raw','delete',1],['background','enhance_process','enhance_process',1]],
        # 'gongdi':[['gongdi','raw','delete',1],['gongdi','enhance_process','enhance_process',1]],
        # 'zengceng':[['zengceng','raw','delete',1],['zengceng','enhance_process','enhance_process',1]],
        # 'yzc':[['yzc','raw','delete',1],['yzc','enhance_process','enhance_process',1]],
        # 'fireSmoke': [['fireSmoke','raw','delete',0]],
        # 'add':[['add','raw','raw',2]],
        # 'yzc_add_bridge':[['yzc_add_bridge','raw','raw',1]],
        # 'yzc_add_wire':[['yzc_add_wire','enhance_process','enhance_process',1]],
        # 'yzc_vague':[['yzc_vague','raw','raw',1]],
       
       'soda':[['soda','raw','raw',1]],
       'visDrone':[['visDrone','raw','raw',1]],
       'dianli':[['dianli','raw','raw',0]],
       'gongdi':[['gongdi','raw','raw',1]],
       'zengceng':[['zengceng','raw','raw',1]],
       'yzc':[['yzc','raw','raw',1]],
       
       
        
    }
    run_list = run_dict[type] # [['yzc','raw','raw',1]]
    input_label_path = os.path.join(input_img_path, 'handle_label')
    output_path = os.path.join(output_img_path, 'output')
    os.makedirs(output_path, exist_ok=True)
    for current_list in run_list: # ['yzc','raw','raw',1]
        folder=current_list[0]
        img_floder_name = current_list[1]
        label_folder_name = current_list[2]
        is_run_cut = current_list[3]  #0 run 1 run_cut 2runt_cut_background
        type_img_path = os.path.join(input_img_path, folder, img_floder_name)
        type_label_path = os.path.join(input_label_path, folder, label_folder_name)
        type_img_output_path = os.path.join(output_path, folder, 'datasets')
        type_label_output_path = os.path.join(output_path, folder, 'labels')
        os.makedirs(type_img_output_path, exist_ok=True)
        os.makedirs(type_label_output_path, exist_ok=True) 
        
        options = {
            0: run,
            1: run_cut,
            2: run_cut_background
        }
        options.get(is_run_cut, run)(type_label_path, type_label_output_path, type_img_path, type_img_output_path,pool_size)
        
        
if __name__ == '__main__':
    type_list = ['soda','visDrone','perDrone','other','dianli','background','gongdi','fireSmoke','add','zengceng','yzc','yzc_add_bridge','yzc_vague','yzc_add_wire']
    input_img_path = r'/mnt/nfs_105/dataset_new/'
    output_img_path = r'/mnt/nfs_105/dataset_new/'
    type_list = ['soda','visDrone','dianli','gongdi','zengceng','yzc']
    type_list = ['yzc']
    for type_name in type_list:
        pool_size = 96
        build_dataset(input_img_path,output_img_path,pool_size, type_name)