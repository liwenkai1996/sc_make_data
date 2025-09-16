'''
统计不同数据包模型和实际标签差异的统计信息，
'''

from tools import *
import pandas as pd
import pickle
def load_data_dict(path):
    data_dict = {}
    for file_id, file_name, file_path in iter_file_id(path):
        if file_name.endswith('res'):
            with open(file_path, 'rb') as f:
                pickle_data = pickle.load(f)
                data_dict[file_id] = pickle_data
    return data_dict   

# 定义一个函数用于计算框体的长和宽
def calculate_box_dimensions(box):
    width = box[2] - box[0]
    height = box[3] - box[1]
    return width, height


def save_excel(data_pack,key):
    # 用于存储整理后的数据，格式为：[{'img_name': xxx, 'gt_label': xxx, 'gt_box': xxx, 'type': xxx}]
    data_list_pre = []
    data_list_gt = []
    for item in data_pack:
        img_name = item.img_name
        for res_compare in item.pre_failed:
            data_list_pre.append({
                'img_name': img_name,
                'gt_label': res_compare.gt_label,
                'gt_box': res_compare.gt_box,
                'type': 'pre_failed'
            })
        for res_compare in item.gt_failed:
            data_list_gt.append({
                'img_name': img_name,
                'gt_label': res_compare.gt_label,
                'gt_box': res_compare.gt_box,
                'type': 'gt_failed'
            })

    # 将数据转换为DataFrame格式
    df_pre = pd.DataFrame(data_list_pre)
    df_gt = pd.DataFrame(data_list_gt)



    # 使用apply方法对每一行数据应用函数，计算出宽和高并添加到DataFrame中
    df_pre[['width', 'height']] = df_pre['gt_box'].apply(calculate_box_dimensions).apply(pd.Series)
    df_gt[['width', 'height']] = df_gt['gt_box'].apply(calculate_box_dimensions).apply(pd.Series)

    # 按图像名称和类型分组，统计每个图像中不同gt_label出现的次数（针对pre_failed）
    img_label_count_pre = df_pre.groupby(['img_name', 'type', 'gt_label']).size().reset_index(name='count')

    # 统计所有图像中不同gt_label的总出现次数（针对pre_failed）
    total_label_count_pre = df_pre['gt_label'].value_counts().reset_index()
    total_label_count_pre.columns = ['gt_label', 'count']

    # 按gt_label分组，计算每个类别框体宽和高的多个统计指标（针对pre_failed）
    category_statistics_pre = df_pre.groupby('gt_label')[['width', 'height']].agg(['mean','median','min','max',
                                                                                lambda x: x.quantile(0.25),
                                                                                lambda x: x.quantile(0.75)])
    category_statistics_pre.columns = ['mean_width','median_width','min_width','max_width', 'q1_width', 'q3_width',
                                    'mean_height','median_height','min_height','max_height', 'q1_height', 'q3_height']
    category_statistics_pre.reset_index(inplace=True)

    # 将category_statistics_pre合并到total_label_count_pre中，新增多列展示每个类别的框体长宽各项统计指标（针对pre_failed）
    total_label_count_pre = pd.merge(total_label_count_pre, category_statistics_pre, on='gt_label', how='left')

    # 按图像名称和类型分组，统计每个图像中不同gt_label出现的次数（针对gt_failed）
    img_label_count_gt = df_gt.groupby(['img_name', 'type', 'gt_label']).size().reset_index(name='count')

    # 统计所有图像中不同gt_label的总出现次数（针对gt_failed）
    total_label_count_gt = df_gt['gt_label'].value_counts().reset_index()
    total_label_count_gt.columns = ['gt_label', 'count']

    # 按gt_label分组，计算每个类别框体宽和高的多个统计指标（针对gt_failed）
    category_statistics_gt = df_gt.groupby('gt_label')[['width', 'height']].agg(['mean','median','min','max',
                                                                                lambda x: x.quantile(0.25),
                                                                                lambda x: x.quantile(0.75)])
    category_statistics_gt.columns = ['mean_width','median_width','min_width','max_width', 'q1_width', 'q3_width',
                                    'mean_height','median_height','min_height','max_height', 'q1_height', 'q3_height']
    category_statistics_gt.reset_index(inplace=True)

    # 将category_statistics_gt合并到total_label_count_gt中，新增多列展示每个类别的框体长宽各项统计指标（针对gt_failed）
    total_label_count_gt = pd.merge(total_label_count_gt, category_statistics_gt, on='gt_label', how='left')

    # 将每个图像中不同gt_label的统计情况保存到Excel文件的相应工作表
    with pd.ExcelWriter(rf'analysis_result_{key}.xlsx') as writer:
        img_label_count_pre.to_excel(writer, sheet_name='Per_Image_Count_pre_failed', index=False)
        img_label_count_gt.to_excel(writer, sheet_name='Per_Image_Count_gt_failed', index=False)

        # 将所有图像中不同gt_label的总统计情况保存到Excel文件的相应工作表
        total_label_count_pre.to_excel(writer, sheet_name='Total_Count_pre_failed', index=False)
        total_label_count_gt.to_excel(writer, sheet_name='Total_Count_gt_failed', index=False)

if __name__ == "__main__":
    data_dict = load_data_dict(r'/home/work/liwenkai/sc_make_data/src/datasets_tools/diff_res')
    key = 'dianli'
    data_pack = data_dict[rf'{key}_iter_diff_revise']
    save_excel(data_pack,key)
    # python ./src/dataClean/make_excel.py