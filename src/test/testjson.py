import xml.etree.ElementTree as ET
import os
import shutil

# def cut_images_based_on_xml(image_base_path, xml_base_path, destination_path):
#     """
#     根据 XML 文件的文件名，从指定的图片文件基础路径下查找对应的图片文件，
#     并将这些图片文件移动到指定的目标文件夹。
#     :param image_base_path: 图片所在的基础路径，包含了分好的文件夹
#     :param xml_base_path: XML 文件所在的基础路径（所有 XML 文件都在这个路径下，未分文件夹）
#     :param destination_path: 目标文件夹，用于存放有对应 XML 文件的图片
#     """
#     # 存储所有 XML 文件的文件名（不包含后缀）
#     xml_file_names_without_ext = []

#     # 遍历 XML 文件所在的基础路径下的所有文件
#     for root, dirs, files in os.walk(xml_base_path):
#         for file in files:
#             if file.endswith('.json'):
#                 # 获取文件名（不包含后缀）
#                 file_name_without_extension = os.path.splitext(file)[0]
#                 xml_file_names_without_ext.append(file_name_without_extension)

#     # 创建目标文件夹，如果不存在
#     if not os.path.exists(destination_path):
#         os.makedirs(destination_path)

#     # 遍历图片所在的基础路径下的所有文件夹及文件
#     for root, dirs, files in os.walk(image_base_path):
#         for file in files:
#             # 获取图片文件名（不包含后缀）
#             image_file_name_without_extension = os.path.splitext(file)[0]
#             if image_file_name_without_extension in xml_file_names_without_ext:
#                 image_file_path = os.path.join(root, file)
#                 destination_file_path = os.path.join(destination_path, file)
#                 shutil.move(image_file_path, destination_file_path)
#                 print(f"已移动 {image_file_path} 到 {destination_file_path}")
#                 continue
            

                
# key = 'zengceng'               
# image_base_path =rf'/mnt/nfs_105/dataset/old_data/extract/{key}/extract/'
# xml_base_path = rf'/mnt/nfs_105/dataset/old_data/sanyun_process/sanyun_json/{key}/extract/'
# destination_path = rf'/mnt/nfs_105/dataset/old_data/sanyun_process/{key}/extract/'
# cut_images_based_on_xml(image_base_path, xml_base_path, destination_path)

def cut_images_based_on_xml(image_base_path, xml_base_path, destination_path):
    """
    根据 XML 文件的文件名，从指定的图片文件基础路径下查找对应的图片文件，
    并将这些图片文件移动到指定的目标文件夹。
    :param image_base_path: 图片所在的基础路径，包含了分好的文件夹
    :param xml_base_path: XML 文件所在的基础路径（所有 XML 文件都在这个路径下，未分文件夹）
    :param destination_path: 目标文件夹，用于存放有对应 XML 文件的图片
    """
    # 存储所有 XML 文件的文件名（不包含后缀）
    xml_file_names_without_ext = []

    # 遍历 XML 文件所在的基础路径下的所有文件
    for root, dirs, files in os.walk(xml_base_path):
        for file in files:
            if file.endswith('.jpeg'):
                # 获取文件名（不包含后缀）
                file_name_without_extension = os.path.splitext(file)[0]
                xml_file_names_without_ext.append(file_name_without_extension)

    # 遍历图片所在的基础路径下的所有文件夹及文件
    for root, dirs, files in os.walk(image_base_path):
        for file in files:
            # 获取图片文件名（不包含后缀）
            image_file_name_without_extension = os.path.splitext(file)[0]
            if image_file_name_without_extension not in xml_file_names_without_ext:
                # image_file_path = os.path.join(root, file)
                # destination_file_path = os.path.join(destination_path, file)
                # shutil.move(image_file_path, destination_file_path)
                # print(f"已移动 {image_file_path} 到 {destination_file_path}")
                print(image_file_name_without_extension)
                continue
            
key = 'gongdi'               
xml_base_path =rf'/mnt/nfs_105/dataset/old_data/sanyun_process/{key}/extract/'
image_base_path = rf'/mnt/nfs_105/dataset/old_data/sanyun_process/sanyun_json/{key}/extract/'
destination_path = rf'/mnt/nfs_105/dataset/old_data/sanyun_process/{key}/extract/'
cut_images_based_on_xml(image_base_path, xml_base_path, destination_path)