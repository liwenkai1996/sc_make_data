import os
import sys
sys.path.append('./src') 
from buildData.buildFolder import output_path
from config.common import *
import random
import shutil
import cv2
random.seed(0)


train_rate = 95
val_rate = 5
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

for doc in os.listdir(output_path):
    print(doc)
    print('='*10)
    if doc == 'sc_datasets':
        continue
    if doc.split(".")[-1] == "zip":
        continue
    for doc2 in os.listdir(os.path.join(output_path, doc)):
        if doc2 == 'datasets':
            for img_file in os.listdir(os.path.join(output_path, doc, doc2)):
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

                shutil.copy(os.path.join(output_path, doc,
                                         'datasets', img_file), img_path)
                shutil.copy(os.path.join(output_path, doc,
                            'labels', label_file), label_path)
