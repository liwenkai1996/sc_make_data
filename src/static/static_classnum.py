import os
import xml.etree.ElementTree as ET
import csv
import pandas as pd
import glob

def count_classes_in_xml_folder(folder_path, csv_file_path):
    # 字典，用于存储类别及其计数
    class_counts = {}

    # 遍历文件夹中的每个XML文件
    for filename in os.listdir(folder_path):
        if filename.endswith('.xml'):
            file_path = os.path.join(folder_path, filename)
            try:
                tree = ET.parse(file_path)
                root = tree.getroot()

                # 处理每个object节点
                for obj in root.findall('object'):
                    class_name = obj.find('name').text
                    if class_name in class_counts:
                        class_counts[class_name] += 1
                    else:
                        class_counts[class_name] = 1
            except ET.ParseError:
                print(f"解析XML文件时出错: {file_path}")

    # 将统计结果写入CSV文件
    with open(csv_file_path, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['类别', '数量'])
        for class_name, count in class_counts.items():
            writer.writerow([class_name, count])

    print(f"类别统计信息已保存至 {csv_file_path}")


def calculate_image_area_ratios(folder_path, csv_file_path):
    # 字典，用于存储每张图片的边界框总面积和图片总面积
    image_area_ratios = {}

    # 遍历文件夹中的每个XML文件
    for filename in os.listdir(folder_path):
        if filename.endswith('.xml'):
            file_path = os.path.join(folder_path, filename)
            try:
                tree = ET.parse(file_path)
                root = tree.getroot()

                # 获取图片的总面积
                width = int(root.find('size/width').text)
                height = int(root.find('size/height').text)
                image_area = width * height

                # 计算所有边界框的总面积
                total_box_area = 0
                for obj in root.findall('object'):
                    xmin = float(obj.find('bndbox/xmin').text)
                    ymin = float(obj.find('bndbox/ymin').text)
                    xmax = float(obj.find('bndbox/xmax').text)
                    ymax = float(obj.find('bndbox/ymax').text)

                    # 计算边界框面积
                    box_area = (xmax - xmin) * (ymax - ymin)
                    total_box_area += box_area

                # 计算边界框总面积与图片总面积的比例
                if image_area > 0:
                    area_ratio = total_box_area / image_area
                else:
                    area_ratio = 0

                # 将结果存入字典
                image_area_ratios[filename] = area_ratio

            except ET.ParseError:
                print(f"解析XML文件时出错: {file_path}")

    # 将统计结果写入CSV文件
    with open(csv_file_path, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['文件名', '面积占比'])
        for filename, ratio in image_area_ratios.items():
            writer.writerow([filename, ratio])

    print(f"图片面积占比信息已保存至 {csv_file_path}")



def merge_csv_files(csv_folder_path, output_csv_path):
    # 使用glob模块查找所有CSV文件
    csv_files = glob.glob(f"{csv_folder_path}/*ratio_counts.csv")
    
    # 创建一个空的列表，用于存储每个DataFrame
    dataframes = []

    # 读取每个CSV文件并添加到列表中
    for csv_file in csv_files:
        df = pd.read_csv(csv_file)
        # 添加一个列，用于标识来源文件
        # df['来源文件'] = csv_file.split('/')[-1]  # 仅保留文件名
        dataframes.append(df)

    # 将所有DataFrame合并为一个
    merged_df = pd.concat(dataframes, ignore_index=True)

    # 将合并后的DataFrame保存为新的CSV文件
    merged_df.to_csv(output_csv_path, index=False)

    print(f"所有CSV文件已合并并保存到 {output_csv_path}")



name = 'yzc_brenner'
name = 'yzc_2024082718_brenner'
name = 'yzc_add_new_brenner'
name = 'zc_2024082718_brenner'
name = 'zengceng_add_new_brenner'
name = 'zengceng_brenner'


# 示例用法
folder_path = rf'/home/data/sr/final_xml/{name}'  # XML文件所在的文件夹路径
csv_file_path = rf'/home/data/sr/final_xml/{name}_class_counts.csv'  # 要保存CSV文件的路径
# count_classes_in_xml_folder(folder_path, csv_file_path)

csv_file_path = rf'/home/data/sr/final_xml/{name}_ratio_counts.csv'  # 要保存CSV文件的路径
# calculate_image_area_ratios(folder_path, csv_file_path)


csv_folder_path = '/home/data/sr/final_xml/'  # 存放CSV文件的文件夹路径
output_csv_path = '/home/data/sr/final_xml/merged_ratios.csv'  # 要保存合并结果的CSV文件路径

merge_csv_files(csv_folder_path, output_csv_path)