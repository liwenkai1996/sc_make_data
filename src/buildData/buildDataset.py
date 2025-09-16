import os
import sys
# sys.path.append('./src') 

# from config.common import *
import random
import shutil
# import cv2
random.seed(0)
from multiprocessing import Pool
output_path = r'/workspace/data1/dataset_obb'
output_path = os.path.join(output_path, 'output')
os.makedirs(output_path, exist_ok=True)

pool_size = 96

train_rate = 97.5
val_rate = 2.5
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





def build_data(output_path,doc,img_file):
    print(doc, img_file)
    file_id =  '.'.join(img_file.split('.')[:-1])
    label_file = file_id + '.txt'
    num = random.uniform(0, 100)
    if num <= train_rate:  # train set
        num2 = random.uniform(0, 100)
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
        
        
    # 检查图像文件是否已经存在
    dst_img_file = os.path.join(img_path, img_file)
    if not os.path.exists(dst_img_file):
        shutil.copy(os.path.join(output_path, doc, 'datasets', img_file), img_path)
    else:
        print(f"Image file {dst_img_file} already exists, skipping.")

    # 检查标签文件是否已经存在
    dst_label_file = os.path.join(label_path, label_file)
    if not os.path.exists(dst_label_file):
        shutil.copy(os.path.join(output_path, doc, 'labels', label_file), label_path)
    else:
        print(f"Label file {dst_label_file} already exists, skipping.")
    


for doc in os.listdir(output_path):
    print(doc)
    # if(doc not in ['yzc_images_add']):
    #     continue
    print('='*10)
    if doc == 'sc_datasets':
        continue
    if doc.split(".")[-1] == "zip":
        continue
    for doc2 in os.listdir(os.path.join(output_path, doc)):
        if doc2 == 'datasets':
            pool = Pool(pool_size)
            files = os.listdir(os.path.join(output_path, doc, doc2))
            pool.starmap(build_data, [(output_path,doc,img_file) for img_file in files])
            pool.close()
            pool.join()



# import os
# import sys
# # sys.path.append('./src') 

# # from config.common import *
# import random
# import shutil
# # import cv2
# random.seed(0)

# # output_path = r'/mnt/nfs_105/dataset_new/'
# output_path = r'/home/data/mmyolo_train/dataset_new/'

# # output_path = os.path.join(output_path, 'output')
# output_path = os.path.join(output_path, 'output')
# os.makedirs(output_path, exist_ok=True)

# train_rate = 95
# val_rate = 5
# os.makedirs(
#     os.path.join(output_path, 'sc_datasets'), exist_ok=True)
# os.makedirs(
#     os.path.join(output_path, 'sc_datasets', 'val'), exist_ok=True)
# os.makedirs(
#     os.path.join(output_path, 'sc_datasets', 'val', 'images'), exist_ok=True)
# os.makedirs(
#     os.path.join(output_path, 'sc_datasets', 'val', 'labels'), exist_ok=True)

# os.makedirs(
#     os.path.join(output_path, 'sc_datasets', 'train'), exist_ok=True)
# os.makedirs(
#     os.path.join(output_path, 'sc_datasets', 'train', 'images'), exist_ok=True)
# os.makedirs(
#     os.path.join(output_path, 'sc_datasets', 'train', 'labels'), exist_ok=True)

# os.makedirs(
#     os.path.join(output_path, 'sc_datasets', 'test'), exist_ok=True)
# os.makedirs(
#     os.path.join(output_path, 'sc_datasets', 'test', 'images'), exist_ok=True)
# os.makedirs(
#     os.path.join(output_path, 'sc_datasets', 'test', 'labels'), exist_ok=True)


# for doc in os.listdir(output_path):
#     print(doc)
#     if(doc not in ['yzc_video']):
#         continue
#     print('='*10)
#     if doc == 'sc_datasets':
#         continue
#     if doc.split(".")[-1] == "zip":
#         continue
#     for doc2 in os.listdir(os.path.join(output_path, doc)):
#         if doc2 == 'datasets':
#             for img_file in os.listdir(os.path.join(output_path, doc, doc2)):
#                 print(doc, img_file)
#                 file_id =  '.'.join(img_file.split('.')[:-1])
#                 label_file = file_id + '.txt'
#                 num = random.uniform(0, 100)
#                 if num <= train_rate:  # train set
#                     num2 = random.uniform(0, 100)
#                     if num2 <= val_rate:
#                         img_path = os.path.join(
#                             output_path, 'sc_datasets', 'val', 'images')
#                         label_path = os.path.join(
#                             output_path, 'sc_datasets', 'val', 'labels')
#                     else:
#                         img_path = os.path.join(
#                             output_path, 'sc_datasets', 'train', 'images')
#                         label_path = os.path.join(
#                             output_path, 'sc_datasets', 'train', 'labels')
#                 else:
#                     img_path = os.path.join(
#                         output_path, 'sc_datasets', 'test', 'images')
#                     label_path = os.path.join(
#                         output_path, 'sc_datasets', 'test', 'labels')
                    
                    
#                 shutil.copy(os.path.join(output_path, doc,
#                             'datasets', img_file), img_path)
#                 shutil.copy(os.path.join(output_path, doc,
#                             'labels', label_file), label_path)
# nohup python ./src/buildData/buildDataset.py > ./log & disown