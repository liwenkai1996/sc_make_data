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



def run(label_input_folder, label_output_folder, img_input_folder, img_output_folder,img_type,pool_size):
    if not os.path.exists(label_input_folder) or not os.path.exists(img_input_folder):
        print(f"{label_input_folder}: path is not exist")
        return
    
    pool = Pool(pool_size)
    files = os.listdir(label_input_folder)
    pool.starmap(run_process, [(label_input_folder, label_output_folder, img_input_folder, img_output_folder, label_name,img_type) for label_name in files])
    pool.close()
    pool.join()
    
def run_not_resize(label_input_folder, label_output_folder, img_input_folder, img_output_folder, img_type, pool_size):
    if not os.path.exists(label_input_folder) or not os.path.exists(img_input_folder):
        print(f"{label_input_folder}: path is not exist")
        return
    
    pool = Pool(pool_size)
    files = os.listdir(label_input_folder)
    pool.starmap(run_process_not_resize, [(label_input_folder, label_output_folder, img_input_folder, img_output_folder, label_name,img_type) for label_name in files])
    pool.close()
    pool.join()

def run_cut(label_input_folder, label_output_folder, img_input_folder, img_output_folder, img_type, pool_size, cut_size=cut_size, min_pix=20):
    if not os.path.exists(label_input_folder) or not os.path.exists(img_input_folder):
        print(f"{label_input_folder} path is not exist")
        return
    
    pool = Pool(pool_size)
    files = os.listdir(img_input_folder)
    pool.starmap(run_cut_process, [(label_input_folder, label_output_folder, img_input_folder, img_output_folder, img_type, cut_size,img_name, min_pix) for img_name in files])
    pool.close()
    pool.join()

# 切纯背景图，只有背景，没有txt，直接生成空名称对应的空txt
def run_cut_background(label_input_folder, label_output_folder, img_input_folder, img_output_folder, img_type, pool_size, cut_size=cut_size):
    if not os.path.exists(img_input_folder):
        print(f"{img_input_folder} path is not exist")
        return
    pool = Pool(pool_size)
    files = os.listdir(img_input_folder)
    pool.starmap(run_cut_background_process, [(label_input_folder, label_output_folder, img_input_folder, img_output_folder,img_name,img_type) for img_name in files])
    pool.close()
    pool.join()


def run_obb(label_input_folder, label_output_folder, img_input_folder, img_output_folder, img_type, pool_size):
    if not os.path.exists(label_input_folder) or not os.path.exists(img_input_folder):
        print(f"{label_input_folder}: path is not exist")
        return
    
    pool = Pool(pool_size)
    files = os.listdir(label_input_folder)
    pool.starmap(run_obb_process, [(label_input_folder, label_output_folder, img_input_folder, img_output_folder, label_name, img_type) for label_name in files])
    pool.close()
    pool.join()




def pad_image(img, target_size, fill_color):
    h, w, _ = img.shape
    padded_img = np.full((target_size, target_size, 3), fill_color, dtype=np.uint8)
    padded_img[:h, :w, :] = img

    return padded_img

def run_process(label_input_folder, label_output_folder, img_input_folder, img_output_folder,label_name,img_type):
    print(f"process label_name: {label_name}")
    file_id = '.'.join(label_name.split('.')[:-1])
    label_input_path = os.path.join(label_input_folder, label_name)  # xml_path
    label_output_path = os.path.join(
        label_output_folder, file_id+'.txt')  # yolo_path
    # label对应的img复制到输出地址
    for img_name in os.listdir(img_input_folder):
        img_id = '.'.join(img_name.split('.')[:-1])
        if img_id == file_id:
            img_input_path = os.path.join(img_input_folder, img_name)
            img = cv2.imread(img_input_path)

            h = img.shape[0]
            w = img.shape[1]
            
            if (h > cut_size or w > cut_size):  # 原图大于cut_size，直接按比例缩小
                scale = cut_size / max(h, w)
                resized_img = cv2.resize(
                    img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
                    # xml转yolo
                convert_annotation(label_output_path, label_input_path, w, h)
                save_img(os.path.join(
                    img_output_folder, img_name), resized_img)
            else:
                
                fill_color = (114, 114, 144)
                padded_img = pad_image(img, cut_size, fill_color)  #右下边进行填充，不改变box位置
                convert_annotation(label_output_path, label_input_path, cut_size, cut_size)
                save_img(os.path.join(
                    img_output_folder, img_name), padded_img)

            return 


def run_process_not_resize(label_input_folder, label_output_folder, img_input_folder, img_output_folder,label_name,img_type):
    print(f"process label_name: {label_name}")
    file_id = '.'.join(label_name.split('.')[:-1])
    label_input_path = os.path.join(label_input_folder, label_name)  # xml_path
    label_output_path = os.path.join(
        label_output_folder, file_id+'.txt')  # yolo_path
    # label对应的img复制到输出地址
    for img_name in os.listdir(img_input_folder):
        img_id = '.'.join(img_name.split('.')[:-1])
        if img_id == file_id:
            img_input_path = os.path.join(img_input_folder, img_name)
            img = cv2.imread(img_input_path)

            h = img.shape[0]
            w = img.shape[1]
            convert_annotation(label_output_path, label_input_path, w, h)
            save_img(os.path.join(img_output_folder, img_name), img)
        
            return 


def run_cut_process(label_input_folder, label_output_folder, img_input_folder, img_output_folder,img_type, cut_size,img_name, min_pix):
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
        label_name = file_id + '.xml'
        label_input_path = os.path.join(label_input_folder, label_name)  # xml_path
        if(not os.path.exists(label_input_path)):
            print(f"label_input_path not exist: {label_name}")
            return 
        img_input_path = os.path.join(img_input_folder, img_name)
        raw_img = cv2.imread(img_input_path)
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
        # if file_id+'.txt' in os.listdir(label_output_folder):
        #     # print('continue')
        #     continue

    
        label_output_path = os.path.join(
            label_output_folder, file_id+'.txt')  # yolo_path

        # # 1若原图小于cut_size*cut_size，则直接输出原图
        if not cutter._need_cut:
            if not only_cut_img:   #只有切图 原图不处理
                img = cv2.imread(img_input_path)
                save_img(os.path.join(img_output_folder, img_name), img)
                h = img.shape[0]
                w = img.shape[1]
                convert_annotation(label_output_path, label_input_path, w, h)
            return
        # 2若大于cut_size*cut_size，则：
        # 2.1、所有框体按letterbox，和原图的比例尺寸缩放
        raw_img = cv2.imread(img_input_path)
        _, ratio, _ = letterbox(raw_img, new_shape=(
            cut_size, cut_size), auto=False)
        h = raw_img.shape[0]
        w = raw_img.shape[1]
        # 2.2、不包含20*20框体的图片都不需要切,直接输出原图及原始标注
        do_cut = False
        for w, h, b, cls_id in box_iter(label_input_path, w, h):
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
                        img_output_folder, img_name), resized_img)
                else:
                    save_img(os.path.join(img_output_folder, img_name), raw_img)

                convert_annotation(label_output_path, label_input_path, w, h)
            return
        # 2.3、包含20*20框体的图片，按cut_size*cut_size切分，并做坐标转换，且剔除大于cut_size*cut_size的目标，输出小图
        for index, items in enumerate(zip(imgs, bounds)):
            label_output_path = os.path.join(
                label_output_folder, file_id+f'_{index}.txt')  # yolo_path

            img_name_type = img_name.split('.')[-1]
            img_cut_path = os.path.join(
                img_output_folder, file_id+f'_{index}.{img_name_type}')

            img, bound = items
            bb_results = []
            for _, _, b, cls_id in box_iter(label_input_path, w, h):
                # 原始坐标做切图坐标偏移
                b_new = [b[0], b[1], b[2], b[3]]  #xmin，xmax，ymin，ymax
                if (cutter.needPadding):
                    b_new = [b[0]+outer_w/2, b[1]+outer_w /
                                2, b[2]+outer_h/2, b[3]+outer_h/2]
                if in_bound(b_new, bound):  #目标被区域包含
                    # 以bound为基再做坐标偏移
                    b_bound = [b_new[0]-bound[0], b_new[1] -
                                bound[0], b_new[2]-bound[2], b_new[3]-bound[2]]
                    bb = convert((cut_size, cut_size), b_bound)
                    bb_results.append((bb, cls_id))
                        
                elif overlap_with_region(b_new,bound):  #目标与区域有交集
                    # 计算重叠部分坐标
                    overlap_box = [max(b_new[0], bound[0]),min(b_new[1], bound[1]),  
                                    max(b_new[2], bound[2]),min(b_new[3], bound[3])]

                    overlap_area = (overlap_box[1] - overlap_box[0]) * (overlap_box[3] - overlap_box[2])
                    b_new_area = (b_new[1] - b_new[0]) * (b_new[3] - b_new[2])

                    # 计算重叠部分面积占目标区域面积的比例
                    overlap_ratio = overlap_area / b_new_area
                    if overlap_ratio > overlap_threshold:  # 交集的区域面积大于overlap_threshold才保留
                        # 重叠部分坐标偏移
                        b_bound = [overlap_box[0]-bound[0], overlap_box[1] -
                                    bound[0], overlap_box[2]-bound[2], overlap_box[3]-bound[2]]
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
                    with open(label_output_path, mode='w') as f:  # 需要保存的txt格式文件路径
                        for bb, cls_id in bb_results:
                            f.write(str(cls_id) + " " +
                                    " ".join([str(a) for a in bb]) + '\n')
                        save_img(img_cut_path, img)

        # 2.4、剔除小于20*20的目标，做全图输出
        if not only_cut_img:  #只有切图 原图不处理
            label_output_path = os.path.join(
                label_output_folder, file_id+'.txt')  # yolo_path

            bb_results = []
            for w, h, b, cls_id in box_iter(label_input_path, w, h):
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
                            img_output_folder, img_name), resized_img)
                    else:
                        save_img(os.path.join(
                            img_output_folder, img_name), raw_img)
    except Exception as e:
        print(e)
        print(file_id)
        return 

def run_cut_background_process(label_input_folder, label_output_folder, img_input_folder, img_output_folder,img_name,img_type):
    print(f"process img_name: {img_name}")
    try:
        file_id = img_name.split('.')[0]
        img_input_path = os.path.join(img_input_folder, img_name)
        raw_img = cv2.imread(img_input_path)
        h = raw_img.shape[0]
        w = raw_img.shape[1]

        cutter = Cutter(img=raw_img, cut_size=cut_size)
        imgs, bounds, outer_w, outer_h = cutter.cut_img()

        label_name = file_id + '.xml'
        label_input_path = os.path.join(label_input_folder, label_name)  # xml_path
        label_output_path = os.path.join(
            label_output_folder, file_id+'.txt')  # yolo_path
        if not cutter._need_cut:
            save_img(os.path.join(
                img_output_folder, img_name), raw_img)
            open(label_output_path, 'a').close()
            return
        else:
            for index, img in enumerate(imgs):
                label_cut_path = os.path.join(
                    label_output_folder, file_id+f'_{index}.txt')  # yolo_path

                img_name_type = img_name.split('.')[-1]
                img_cut_path = os.path.join(
                    img_output_folder, file_id+f'_{index}.{img_name_type}')
                open(label_cut_path, 'a').close()
                save_img(img_cut_path, img)
            if (h > cut_size or w > cut_size):  # 原图大于cut_size，直接按比例缩小
                scale = cut_size / max(h, w)
                resized_img = cv2.resize(
                    raw_img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
                save_img(os.path.join(
                    img_output_folder, img_name), resized_img)
            else:
                save_img(os.path.join(
                    img_output_folder, img_name), raw_img)
            open(label_output_path, 'a').close()

    except Exception as e:
        print(e)
        print(file_id)
        return

wide_list = ['DJI_20250331162530_0014_V','DJI_20250401105419_0005_V','DJI_20250401105448_0006_V','DJI_20250325170834_0001_V',
             'DJI_20250325171223_0002_V','DJI_20250325171612_0003_V','DJI_20250325172214_0001_V','DJI_20250325172603_0002_V',
             'DJI_20250325172952_0003_V','DJI_20250325173340_0004_V','DJI_20250326151229_0004_V','DJI_20250326151313_0005_V',
             'DJI_20250326162034_0004_V','DJI_20250326162122_0005_V','DJI_20250326162204_0006_V','DJI_20250326162326_0007_V',
             'DJI_20250326162418_0008_V','org_9bdbc361e4fb04da_1742806954000','org_9960d88a891126f7_1742807110000']
def get_suffix_name(img_input_path,img_type,file_id):
    if(img_type == 'wide'):   #广角图片
        file_id = file_id + '_' + 'wide'
    elif(img_type == 'zoom'):
        file_id = file_id + '_' + 'zoom'
    elif(img_type == 'vague'):
        file_id = file_id + '_' + 'vague'
    elif(img_type == 'adapt'):
        exif = get_exif(img_input_path)
        focalLength = float(exif['FocalLength'])
        if(focalLength>15):
            file_id = file_id + '_' + 'zoom'
        else:
            file_id = file_id + '_' + 'wide'
    elif(img_type == 'list'):  #列表里都是包含广角的
        name = '_'.join(file_id.split('_')[:-2])
        if(name in wide_list):
            file_id = file_id + '_' +'wide'
        else:
            file_id = file_id + '_' + 'zoom'
    return file_id
        
    


def run_obb_process(label_input_folder, label_output_folder, img_input_folder, img_output_folder,label_name,img_type):
    print(f"process label_name: {label_name}")
    file_id = '.'.join(label_name.split('.')[:-1])
    label_input_path = os.path.join(label_input_folder, label_name)  # xml_path
    # label对应的img复制到输出地址
    for img_name in os.listdir(img_input_folder):
        img_id = '.'.join(img_name.split('.')[:-1])
        img_suffix = img_name.split('.')[-1]
        # if(img_id!='c028931cc0dd6b6125c9d5341b827ba1'):
        #     continue
        
        if img_id == file_id:
            img_input_path = os.path.join(img_input_folder, img_name)
            new_file_id = get_suffix_name(img_input_path,img_type,file_id)
            label_output_path = os.path.join(label_output_folder, new_file_id+'.txt')  # yolo_path
            img_output_path = os.path.join(img_output_folder, new_file_id+'.'+ img_suffix) # img_path
            # if os.path.exists(label_output_path) and os.path.exists(img_output_path):
            #     print(f"已处理过: {label_name}，跳过处理")
            #     return
            
            img = cv2.imread(img_input_path)
            h = img.shape[0]
            w = img.shape[1]
            bounds_final = convert_annotation_obb(label_output_path, label_input_path, w, h)
            padded_img,padded_w,padded_h = pad_image_to_obb_bbox(img_input_path, bounds_final)
            if (h > cut_size or w > cut_size):  # 原图大于cut_size，直接按比例缩小
                scale = cut_size / max(padded_h, padded_w)
                resized_img = cv2.resize(
                    padded_img, (int(padded_w * scale), int(padded_h * scale)), interpolation=cv2.INTER_AREA)
                    # xml转yolo
                save_img(img_output_path, resized_img)
            else:  #否则直接返回padding图
                save_img(img_output_path, padded_img)
            return 

def build_dataset(input_img_path,input_label_path, output_img_path,pool_size,type):
    #dataset_new处理数据集对应关系和处理流程


    run_dict = {
       
    # 'xn_vague':[['xn_vague','images_raw','labels_raw',3]],   
    # 'soda':[['soda','images_raw','labels_delete',3]],
    # 'visDrone':[['visDrone','images_raw','labels_delete',3]],
    
    # 'fireSmoke': [['fireSmoke','images_raw','labels_delete',3]],
    # 'cow':[['cow','images_raw','labels_delete',3]],
    # 'sheep':[['sheep','images_raw','labels_delete',3]],
    # 'yzc_video':[['yzc_video','images_raw','labels_delete',3]],
    # 'yzc_sr':[['yzc_sr','images_raw','labels_delete',3]],
    # 'yzc_vague':[['yzc_vague','images_raw','labels_delete',3]],
    # 'highway':[['highway','images_raw','labels_delete',3]],
    
    # 'xn_video':[['xn_video','images_raw','labels_raw',3],['xn_video','enhance_process','enhance_process',3]],  
    # 'zengceng':[['zengceng','images_raw','labels_delete',3],['zengceng','enhance_process','enhance_process',3]],
    # 'perDrone':[['perDrone','images_raw','labels_delete',0],['perDrone','enhance_process','enhance_process',0]],
    # 'dianli':[['dianli','images_raw','labels_delete',0],['dianli','enhance_process','enhance_process',0]],
    # 'gongdi':[['gongdi','images_raw','labels_delete',3],['gongdi','enhance_process','enhance_process',3]],
    # 'yzc_images':[['yzc_images','images_raw','labels_delete',3],['yzc_images','enhance_process','enhance_process',3]],
    # 'ltgs':[['ltgs','images_raw','labels_delete',3],['ltgs','enhance_process','enhance_process',3]],
    # 'yzc_images_add':[['yzc_images_add','images_raw','labels_delete',3],['yzc_images_add','enhance_process','enhance_process',3]],
    

    'perDrone':[['perDrone','images_raw','labels_raw',4,'zoom']],
    'xn_vague':[['xn_vague','images_raw','labels_raw',4,'vague']],   
    'xn_video':[['xn_video','images_raw','labels_raw',4,'zoom']], 
    'fireSmoke': [['fireSmoke','images_raw','labels_raw',4,'zoom']],
    'cow':[['cow','images_raw','labels_raw',4,'zoom']],
    'sheep':[['sheep','images_raw','labels_raw',4,'zoom']],
    'yzc_video':[['yzc_video','images_raw','labels_raw',4,'wide']],  
    'visDrone':[['visDrone','images_raw','labels_raw',4,'wide']],  
    'dianli':[['dianli','images_raw','labels_raw', 4,'zoom']],  
    
    # 'zengceng':[['zengceng','images_raw','labels_raw',4,'zoom'],['zengceng','images_vague','labels_vague',4,'vague']],  
    # 'gongdi':[['gongdi','images_raw','labels_raw',4,'zoom'],['gongdi','images_vague','labels_vague',4,'vague']],  
    # 'yzc_images':[['yzc_images','images_raw','labels_raw',4, 'zoom'], ['yzc_images','images_vague','labels_vague',4,'vague']],  
    # 'yzc_images_add':[['yzc_images_add','images_raw','labels_raw',4,'zoom'], ['yzc_images_add','images_vague','labels_vague',4,'vague']], 
    # 'ltgs':[['ltgs','images_raw','labels_raw',4,'adapt'],['ltgs','images_vague','labels_vague',4,'vague']],   
    # 'caiji':[['caiji','images_raw','labels_raw',4, 'list'],['caiji','images_vague','labels_vague',4, 'vague']],
    
    'zengceng':[['zengceng','images_vague','labels_vague',4,'vague']],  
    'gongdi':[['gongdi','images_vague','labels_vague',4,'vague']],   
    'yzc_images':[['yzc_images','images_vague','labels_vague',4,'vague']],  
    'yzc_images_add':[ ['yzc_images_add','images_vague','labels_vague',4,'vague']], 
    'ltgs':[['ltgs','images_vague','labels_vague',4,'vague']],
    'caiji':[['caiji','images_vague','labels_vague',4, 'vague']],
     
    }
    run_list = run_dict[type]


    output_path = os.path.join(output_img_path, 'output')
    os.makedirs(output_path, exist_ok=True)
    for current_list in run_list:
        folder=current_list[0]
        img_floder_name = current_list[1]
        label_folder_name = current_list[2]
        is_run_cut = current_list[3]  #0 run 1 run_cut 2runt_cut_background
        img_type = current_list[4]   #images_types = ['wide','zoom','list','adapt']   #四种情况， 广角，变焦，列表（根据已有列表将广角筛出来，之后分包后不要这个字段）,根据图片信息自适应
        type_img_path = os.path.join(input_img_path, folder, img_floder_name)
        type_label_path = os.path.join(input_label_path, folder, label_folder_name)
        type_img_output_path = os.path.join(output_path, folder, 'datasets')
        type_label_output_path = os.path.join(output_path, folder, 'labels')
        os.makedirs(type_img_output_path, exist_ok=True)
        os.makedirs(type_label_output_path, exist_ok=True) 
        
        options = {
            0: run,
            1: run_cut,
            2: run_cut_background,
            3: run_not_resize,
            4: run_obb,
            
        }
        
        options.get(is_run_cut, run)(type_label_path, type_label_output_path, type_img_path, type_img_output_path,img_type,pool_size)
        
        
if __name__ == '__main__':
    # type_list = ['soda','visDrone','perDrone','other','dianli','background',
    #              'gongdi','fireSmoke','add','zengceng','yzc',
    #              'yzc_vague','yzc_add_wire','yzc_wide','yzc_truck_machine','yzc_add_new','yzc_vague_sr']
    # input_img_path = r'/workspace/liling/data/dataset/'
    # input_label_path = '/workspace/data1/dataset/handle_label/'
    
    input_img_path = r'/workspace/data1/caiji/'
    input_label_path = r'/workspace/data1/caiji/handle_label/'
    
    output_img_path = r'/workspace/data1/dataset_obb/'

    # type_list = ['soda','visDrone','perDrone','xn_video','xn_vague','dianli','gongdi','fireSmoke','zengceng','yzc_images',
    #              'yzc_vague','yzc_sr','yzc_video','ltgs','sheep','cow','highway','yzc_images_add']
    # type_list = ['zengceng','gongdi','ltgs','dianli','yzc_images','yzc_images_add','yzc_video','visDrone'
    #              ,'perDrone','xn_video','xn_vague','fireSmoke','sheep','cow',]
    type_list = ['caiji']
    # type_list = ['dianli','perDrone','xn_video','xn_vague','fireSmoke','sheep','cow',]
    # type_list = ['zengceng','gongdi','ltgs','yzc_images','yzc_images_add','yzc_video','visDrone']
    # type_list = ['ltgs','gongdi','zengceng','yzc_images','yzc_images_add']
    for type_name in type_list:
        # if(type_name!='gongdi'):
        #     continue
        pool_size = 64
        build_dataset(input_img_path,input_label_path,output_img_path,pool_size, type_name)
    # ps aux | grep python
    # pkill -9 -f "./src/process/crfImg.py"
        
        
        
        
