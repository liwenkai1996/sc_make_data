"""将切图中原图的那部分缩小到cut_size"""

import os
import sys
sys.path.append('./src')
from config.common import *
import random
import shutil
import cv2



output_path = "/mnt/nfs_105/dataset_new/output/"
os.makedirs(
    os.path.join(output_path, 'sc_datasets_new_second'), exist_ok=True)
os.makedirs(
    os.path.join(output_path, 'sc_datasets_new_second', 'val'), exist_ok=True)
os.makedirs(
    os.path.join(output_path, 'sc_datasets_new_second', 'val', 'images'), exist_ok=True)
os.makedirs(
    os.path.join(output_path, 'sc_datasets_new_second', 'val', 'labels'), exist_ok=True)

os.makedirs(
    os.path.join(output_path, 'sc_datasets_new_second', 'train'), exist_ok=True)
os.makedirs(
    os.path.join(output_path, 'sc_datasets_new_second', 'train', 'images'), exist_ok=True)
os.makedirs(
    os.path.join(output_path, 'sc_datasets_new_second', 'train', 'labels'), exist_ok=True)

os.makedirs(
    os.path.join(output_path, 'sc_datasets_new_second', 'test'), exist_ok=True)
os.makedirs(
    os.path.join(output_path, 'sc_datasets_new_second', 'test', 'images'), exist_ok=True)
os.makedirs(
    os.path.join(output_path, 'sc_datasets_new_second', 'test', 'labels'), exist_ok=True)


input_path = "/mnt/nfs_105/dataset/output/sc_datasets_new/val/"
output_path = "/mnt/nfs_105/dataset/output/sc_datasets_new_second/val/"


for filename in os.listdir(os.path.join(input_path, 'images')):
    file_id = filename.split('.')[0]
    labelname = file_id + '.txt'
    image_path = os.path.join(input_path, 'images', filename)
    label_path = os.path.join(input_path, 'labels', labelname)

    # 检查文件是否存在
    if not os.path.isfile(image_path) or not os.path.isfile(label_path):
        continue

    img = cv2.imread(image_path)
    height, width, _ = img.shape
    print(filename, height, width)
    if (height > cut_size or width > cut_size):
        scale = cut_size / max(height, width)
        resized_img = cv2.resize(
            img, (int(width * scale), int(height * scale)), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(output_path, 'images', filename), resized_img)
    else:
        shutil.copy(os.path.join(input_path, 'images', filename),
                    os.path.join(output_path, 'images', filename))

    shutil.copy(os.path.join(input_path, 'labels', labelname),
                os.path.join(output_path, 'labels', labelname))
