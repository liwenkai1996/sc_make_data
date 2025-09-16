"""过滤数据集中的包含翻转和色彩增强的图片"""

import os
import sys
import sys
sys.path.append('./src') 
from config.common import *
import random
import shutil
import cv2

output_path = "/mnt/nfs_105/dataset/output/"
os.makedirs(
    os.path.join(output_path, 'sc_datasets_new'), exist_ok=True)
os.makedirs(
    os.path.join(output_path, 'sc_datasets_new', 'val'), exist_ok=True)
os.makedirs(
    os.path.join(output_path, 'sc_datasets_new', 'val', 'images'), exist_ok=True)
os.makedirs(
    os.path.join(output_path, 'sc_datasets_new', 'val', 'labels'), exist_ok=True)

os.makedirs(
    os.path.join(output_path, 'sc_datasets_new', 'train'), exist_ok=True)
os.makedirs(
    os.path.join(output_path, 'sc_datasets_new', 'train', 'images'), exist_ok=True)
os.makedirs(
    os.path.join(output_path, 'sc_datasets_new', 'train', 'labels'), exist_ok=True)

os.makedirs(
    os.path.join(output_path, 'sc_datasets_new', 'test'), exist_ok=True)
os.makedirs(
    os.path.join(output_path, 'sc_datasets_new', 'test', 'images'), exist_ok=True)
os.makedirs(
    os.path.join(output_path, 'sc_datasets_new', 'test', 'labels'), exist_ok=True)


input_path = "/mnt/nfs_105/dataset/output/sc_datasets/train/"
output_path = "/mnt/nfs_105/dataset/output/sc_datasets_new/train/"

for filename in os.listdir(os.path.join(input_path, 'images')):
    print(filename)
    file_id = filename.split('.')[0]
    labelname = file_id + '.txt'
    image_path = os.path.join(input_path, 'images', filename)
    label_path = os.path.join(input_path, 'labels', labelname)

    # 检查文件是否存在
    if not os.path.isfile(image_path) or not os.path.isfile(label_path):
        continue
    name_list = file_id.split('_')
    if ("color" in name_list or "flipped" in name_list):
        continue

    shutil.copy(os.path.join(input_path, 'images', filename),
                os.path.join(output_path, 'images', filename))

    shutil.copy(os.path.join(input_path, 'labels', labelname),
                os.path.join(output_path, 'labels', labelname))
