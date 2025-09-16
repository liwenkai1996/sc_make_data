import os
import cv2
import sys
import shutil
sys.path.append('./src')
from tools.fileTools import make_dir
def start(input_img_folder,output_img_folder,input_label_folder,output_label_folder,edge):
    make_dir(output_img_folder)
    make_dir(output_label_folder)
    print(output_img_folder)
    for file_name_with_extension in os.listdir(input_img_folder):
        if file_name_with_extension.find('small')>= 0 or file_name_with_extension.find('other') >= 0:
            continue
        print(file_name_with_extension)
        file_name = os.path.splitext(file_name_with_extension)[0]
        label_name_with_extension = file_name + '.xml'
        source_label_file = os.path.join(
            input_label_folder, label_name_with_extension)
        source_img_file = os.path.join(
            input_img_folder, file_name_with_extension)
        img = cv2.imread(source_img_file)
        height, width, _ = img.shape
        if not os.path.exists(source_label_file) or not os.path.exists(source_img_file):
            continue
        if(max(height,width)<edge):
            continue

        destination_label_file = os.path.join(
            output_label_folder, label_name_with_extension)
        destination_img_file = os.path.join(
            output_img_folder, file_name_with_extension)
        shutil.copyfile(source_label_file, destination_label_file)
        shutil.copyfile(source_img_file, destination_img_file)
        

edge = 400
input_img_folder = '/mnt/nfs_105/fire_smoke/fire_smoke_dataset4c4/JPEGImages/'
input_label_folder = '/mnt/nfs_105/fire_smoke/fire_smoke_dataset4c4/Annotations/'
output_img_folder = '/mnt/nfs_105/fire_smoke/fire_smoke_filter/images/'
output_label_folder = '/mnt/nfs_105/fire_smoke/fire_smoke_filter/labels/'

start(input_img_folder,output_img_folder,input_label_folder,output_label_folder,edge)