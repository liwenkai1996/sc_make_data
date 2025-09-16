'''
根据csv将异常的图片和xml挪走
'''

import os
import shutil
import csv


def organize_files(csv_path, image_path, xml_path, save_path):
    """
    :param csv_path: csv文件的完整路径，该文件包含数据包名称和文件名称等信息
    :param image_path: 图片数据所在的完整目录路径
    :param xml_path: xml文件所在的完整目录路径
    :param save_path: 用于保存整理后文件结构的目标目录路径
    """
    file_info = []
    with open(csv_path, 'r', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        next(reader)  # 跳过标题行，如果有标题行的话
        for row in reader:
            file_info.append(row)

    move_folder = os.path.join(save_path, 'move')
    os.makedirs(move_folder, exist_ok=True)
    move_label_folder = os.path.join(move_folder, 'handle_label')
    os.makedirs(move_label_folder, exist_ok=True)


    for item in file_info:
        pack_name = item[0]
        pic_file_name = item[1]
        # if(pack_name!='zengceng'):
        #     continue
        print(rf'process {pic_file_name}')
        file_base_name, file_ext = os.path.splitext(pic_file_name)
        xml_file_name = file_base_name + '.xml'  # 假设xml文件名与图片文件名对应，只是后缀为xml

        # 在move文件夹下创建对应数据包名称的文件夹并移动图片文件
        move_image_pack_folder = os.path.join(move_folder, pack_name)
        os.makedirs(move_image_pack_folder, exist_ok=True)
        move_image_pack_folder = os.path.join(move_image_pack_folder, 'images_raw')
        os.makedirs(move_image_pack_folder, exist_ok=True)
        
        source_image_pack_folder = os.path.join(image_path, pack_name,'images_raw')
        source_image_path = os.path.join(source_image_pack_folder, pic_file_name)
        target_image_path = os.path.join(move_image_pack_folder, pic_file_name)
        if os.path.exists(source_image_path):
            shutil.copy(source_image_path, target_image_path)
            os.remove(source_image_path)
            

        # 在move/handle_label文件夹下创建对应数据包名称的文件夹并移动xml文件
        move_label_pack_folder = os.path.join(move_label_folder, pack_name)
        os.makedirs(move_label_pack_folder, exist_ok=True)
        move_label_pack_folder = os.path.join(move_label_pack_folder, 'labels_raw')
        os.makedirs(move_label_pack_folder, exist_ok=True)
        
        source_label_pack_folder = os.path.join(xml_path, pack_name,'labels_raw')
        source_xml_path = os.path.join(source_label_pack_folder, xml_file_name)
        target_xml_path = os.path.join(move_label_pack_folder, xml_file_name)
        if os.path.exists(source_xml_path):  # 确保xml文件存在才进行复制操作
            shutil.copy(source_xml_path, target_xml_path)
            os.remove(source_xml_path)
            
            
            
if __name__ == "__main__":
    # csv_path = "./src/dataClean/abnormal/file_ground_whr2.csv"  
    csv_path = "./src/dataClean/abnormal/file_ground_width300.csv"  
    image_path = "/mnt/nfs_105/dataset_new/"  
    xml_path = "/mnt/nfs_105/dataset_new/handle_label/"  
    save_path = "/mnt/nfs_105/dataset_new/"  
    organize_files(csv_path, image_path, xml_path, save_path)