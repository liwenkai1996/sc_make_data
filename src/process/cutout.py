import shutil
import os
import xml.etree.ElementTree as ET
import cv2
import sys
sys.path.append('./src')
from tools.fileTools import make_dir
#扣出不同class的图片
def parse_xml(xml_file, class_name):
    tree = ET.parse(xml_file)
    root = tree.getroot()
    
    objects = root.findall('object')
    objects_list = []
    for obj in objects:
        name = obj.find('name').text
        if name == class_name:
            bndbox = obj.find('bndbox')
            xmin = int(bndbox.find('xmin').text)
            ymin = int(bndbox.find('ymin').text)
            xmax = int(bndbox.find('xmax').text)
            ymax = int(bndbox.find('ymax').text)
            objects_list.append([xmin, ymin, xmax, ymax])
    return objects_list

def cutout(input_img_folder,input_label_folder,output_folder,class_name):
    make_dir(output_folder)
    img_files = os.listdir(input_img_folder)
    label_files = os.listdir(input_label_folder)
    
    for img_file in img_files:
        print(img_file)
        img_name = os.path.splitext(img_file)[0]
        img_suffix = os.path.splitext(img_file)[1]
        xml_file = img_name + '.xml'
        if xml_file in label_files:
            img_path = os.path.join(input_img_folder, img_file)
            label_path = os.path.join(input_label_folder, xml_file)
            objects_list = parse_xml(label_path, class_name)
            if(len(objects_list)!=0):
                for obj_list in objects_list:
                    xmin, ymin, xmax, ymax = obj_list
                    img = cv2.imread(img_path)
                    cropped_img = img[ymin:ymax, xmin:xmax]
                    cropped_name = str(ymin)+'_'+str(ymax)+'_'+str(xmin)+'_'+str(xmax)
                    output_path = os.path.join(output_folder, img_name+ '_' +class_name+'_'+cropped_name + img_suffix)
                    cv2.imwrite(output_path, cropped_img)
          

def process_pkl(img_folder):
    import pickle
    
    pickle_file_path = '/opt/users/lwk/sc_submit_handle/duplicate_dict_zengcheng.pkl'

    # 读取 Pickle 文件
    with open(pickle_file_path, 'rb') as file:
        data = pickle.load(file)
  
    only_img = []  # 唯一图片
    like_img = []  # 相似图片

    for img, img_list in data.items():
        if img not in only_img and img not in like_img:
            only_img.append(img)
            like_img.extend(img_list)
    print(len(only_img),len(list(set(like_img))))
    i = 0
    for file_name_with_extension in os.listdir(img_folder):
        if(file_name_with_extension not in only_img):
            i+=1
            print(file_name_with_extension,i)
            file_path = os.path.join(img_folder, file_name_with_extension)
            os.remove(file_path)
if __name__ == '__main__':
    # classes = [
    # 'gap','ground','head','helmet','offground','safebelt','vest','puddle','crane','tower crane','hook',
    # 'machine','ship','slogan','fire','smoke','buoy','hole safety','hole unsafety','rebar','scar',
    # ]
    # input_img_folder = '/mnt/nfs_105/dataset_new/zengceng/raw/'
    # input_label_folder = '/mnt/nfs_105/dataset_new/handle_label/zengceng/raw/'
    # output_folder = '/opt/users/lwk/sc_submit_handle/testCutout/'
    # class_name = 'puddle'         
    # cutout(input_img_folder,input_label_folder,output_folder,class_name)
    img_folder='/mnt/nfs_105/dataset/zengceng/predict/zengceng_10/'
    process_pkl(img_folder)