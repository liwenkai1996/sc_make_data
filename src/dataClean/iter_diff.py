from ultralytics import YOLO
from tools import *
import os
import pickle
import pandas as pd
import matplotlib.pyplot as plt

"""
比较标签与预测的异同,筛查数据集问题
"""


def save_results(results_dict, save_path):
    with open(save_path, 'wb') as f:
        pickle.dump(results_dict, f)
        
def read_all_prediction_results(read_path):
    with open(read_path, 'rb') as f:
        results = pickle.load(f)

    return results



def model_predict(model_path, pack_name, img_path,predict_save_path,img_sz,conf=0.25):
    model = YOLO(model_path)
    prediction_results = {}
    for idx, (file_id, file_name, file_path) in enumerate(iter_file_id(img_path)):
        if idx != 0 and idx % 500 == 0:
            print(f'==================== {idx} ====================')
        # if(file_name!='DJI_0238_5365.jpg'):
        #     continue
        res = model.predict(source=file_path, imgsz=img_sz, conf=conf, half=True, save=False)[0]
        pre_boxes = res.boxes.xyxy.cpu().numpy().tolist()
        pre_labels_tmp = res.boxes.cls.cpu().numpy()
        pre_labels = []
        pre_confs = res.boxes.conf.cpu().numpy()

        # 异常标签名称修正
        for item in pre_labels_tmp:
            item = res.names[item]
            item = item.replace(',', '')
            if item == 'hole safety':
                item = 'hole_safety'
            if item == 'hole unsafety':
                item = 'hole_unsafety'
            if item == 'tower crane':
                item = 'tower_crane'
            pre_labels.append(item)
        
        prediction_results[file_name] = {
            'pre_boxes': pre_boxes,
            'pre_labels': pre_labels,
            'pre_confs': pre_confs
        }
    
    
    save_results(prediction_results, predict_save_path)


def get_diff(predict_save_path,img_path, xml_path, diff_save_path,chart_save_path):
    prediction_results = read_all_prediction_results(predict_save_path)
    total_res = []
    for idx, (file_id, file_name, file_path) in enumerate(iter_file_id(img_path)):
        if file_name not in prediction_results:
            print(f"文件名 {file_name} 不存在于读取结果中")
            continue
        
        # if file_name!="9999962_00000_d_0000049.jpg":
        #     continue
        
        
        print(rf'process {file_name}')
        pre_boxes = prediction_results[file_name]['pre_boxes']
        pre_labels = prediction_results[file_name]['pre_labels']
        pre_confs = prediction_results[file_name]['pre_confs']
        xml_name = '.'.join([file_id, 'xml'])
        xml_file_path = os.path.join(xml_path, xml_name)
        if not os.path.exists(xml_file_path):
            continue
        # 获取xml标签
        boxes, labels = get_xml_obj(xml_file_path)

        # 标签、预测异同比较
        # res_compare = compare_boxes_sec(boxes, labels, pre_boxes, pre_labels, pre_confs, thresh=0.5,extra_list=['head','vest','safebelt','helmet','ground','offground'])

        res_compare = compare_boxes_thi(boxes, labels, pre_boxes, pre_labels, pre_confs, thresh=0.5)
        diff_info = DiffInfo(img_name=file_name, xml_name=xml_name)

        # 搜集比较信息   有gt和pre
        # for item in res_compare:
        #     if item.res == True:
        #         diff_info.compare_pass += 1
        #     else:
        #         diff_info.compare_failed += 1
        #         if item.pre_box == None:
        #             diff_info.pre_failed.append(item)
        #         elif item.gt_box == None:
        #             diff_info.gt_failed.append(item)
        
        #只有没匹配上的，都加在gt_failed
        # for item in res_compare:
        #     # diff_info.gt_failed.append(item)
        #     if item.pre_box == None:
        #         diff_info.pre_failed.append(item)
        #     elif item.gt_box == None:
        #         diff_info.gt_failed.append(item)
        
        for item in res_compare:   #compare_boxes_thi   gt_failed  没匹配上   pre_failed  匹配错了
            if item.res == False:
                if item.pre_box == None:
                    diff_info.gt_failed.append(item)    
                else:
                    diff_info.pre_failed.append(item)
             
        

        total_res.append(diff_info)
    
    save_results(total_res,diff_save_path)
    # 统计图
    compare_pass = []
    compare_failed = []
    gt_failed = []
    pre_failed = []

    cnt = 0
    for item in total_res:
        compare_pass.append(item.compare_pass)
        compare_failed.append(item.compare_failed)
        gt_failed.append(len(item.gt_failed))
        pre_failed.append(len(item.pre_failed))
    data = {
        'compare_pass': compare_pass,
        'compare_failed': compare_failed,
        'gt_failed': gt_failed,
        'pre_failed': pre_failed
    }

    df = pd.DataFrame(data)
    # 描述性统计
    desc_stats = df.describe()
    # 计算各列值的出现频率
    compare_failed_counts = df['compare_failed'].value_counts().sort_index()
    gt_failed_counts = df['gt_failed'].value_counts().sort_index()
    pre_failed_counts = df['pre_failed'].value_counts().sort_index()
    # 创建图表和子图
    fig, axs = plt.subplots(nrows=1, ncols=2, figsize=(14, 6))
    # 绘制折线图
    axs[0].plot(compare_failed_counts.index, compare_failed_counts.values, marker='o', linestyle='-', label='Compare Failed')
    axs[0].plot(gt_failed_counts.index, gt_failed_counts.values, marker='o', linestyle='-', label='GT Failed')
    axs[0].plot(pre_failed_counts.index, pre_failed_counts.values, marker='o', linestyle='-', label='Pre Failed')
    axs[0].set_title('Frequency of Values')
    axs[0].set_xlabel('Values')
    axs[0].set_ylabel('Frequency')
    axs[0].legend()
    axs[0].grid(True)
    # 显示描述性统计数据
    cell_text = []
    for row in desc_stats.index:
        cell_text.append(desc_stats.loc[row].tolist())
    axs[1].table(cellText=cell_text, colLabels=desc_stats.columns, rowLabels=desc_stats.index, loc='center')
    axs[1].axis('off')  # 关闭坐标轴
    axs[1].set_title('Descriptive Statistics')

    # 调整布局并保存图形
    plt.tight_layout()
    plt.savefig(chart_save_path, dpi=300, bbox_inches='tight')  # 保存图表
    plt.close(fig)  # 关闭图表，释放内存

    print(f"图表已保存到 {chart_save_path}")
    plt.show()
    

if __name__ == '__main__':
    
    img_sz = 2560
    
    # img_sz = 1920
    type_list = ['soda','visDrone','perDrone','other','dianli','gongdi','fireSmoke','zengceng','yzc_images',
                    'yzc_vague','yzc_sr','yzc_video_crop','ltgs','sheep','cow','highway','yzc_video']
    pack_name = 'dianli'

    model_path = r'/home/model/od/yolov8/v2.2/2560_mosaic/best.pt'
    # model_path = '/home/model/od/yolov8/v3/v3.1/1920_rfb_multiseam/best.pt'
    
    img_path = rf'/mnt/nfs_105/dataset_new/{pack_name}/images_raw'
    xml_path = rf'/mnt/nfs_105/dataset_new/handle_label/{pack_name}/labels_raw'   #原始
    # xml_path = rf'/mnt/nfs_105/dataset/visDrone_test/handle_label/{pack_name}/labels_raw/'   #修改过一次的xml  只有visDrone

    save_root= rf'./src/datasets_tools/diff_res'
    predict_save_path = os.path.join(save_root, rf'{pack_name}_prediction_results.pkl')
    diff_save_path = os.path.join(save_root, f'{pack_name}_iter_diff_revise.res')
    chart_save_path = os.path.join(save_root, f"{pack_name}_chart.png")
    mkdir(save_root)

   
    model_predict(model_path, pack_name, img_path, predict_save_path, img_sz,conf=0.25)
    get_diff(predict_save_path,img_path, xml_path, diff_save_path, chart_save_path)
    #  python /home/work/liwenkai/sc_make_data/src/dataClean/iter_diff.py 
