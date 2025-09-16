import os
import shutil
import glob
import random

def split_files(input_folder,out_folder):
    # Create output folders for images and xml files

    image_folder = os.path.join(out_folder, "images")
    xml_folder = os.path.join(out_folder, "xml")
    os.makedirs(image_folder, exist_ok=True)
    os.makedirs(xml_folder, exist_ok=True)
    # Loop through all subfolders in the input folder
    try:
        for root, dirs, files in os.walk(input_folder):
            for subfolder in dirs:
                
                    # Get a list of image files in the subfolder
                    image_files = glob.glob(os.path.join(root, subfolder, "*.jpg"))
                    
                    # Copy image files to the images folder
                    for image_file in image_files:
                        if(os.path.exists(image_file)):
                            print(image_file)
                            shutil.copy(image_file, image_folder)
                    
                    # Get a list of xml files in the subfolder
                    xml_files = glob.glob(os.path.join(root, subfolder, "*.xml"))
                    
                    # Copy xml files to the xml folder
                    for xml_file in xml_files:
                        if(os.path.exists(xml_file)):
                            print(xml_file)
                            shutil.copy(xml_file, xml_folder)
    except Exception as e:
        print("An error occurred:", e)

# input_folder = r"E:\dataset\animal\usage\sheep"
# out_folder = r'E:\dataset\animal\usage\sheep_output'
# split_files(input_folder,out_folder)

#随机删除
# def delete_images(input_path):
#     image_list = os.listdir(input_path)
#     index = 0
#     while index < len(image_list):
#         random_number = random.randint(1, 10)
#         index += random_number
#         if index < len(image_list):
#             os.remove(os.path.join(input_path, image_list[index]))
#         else:
#             break

# input_path = r"E:\dataset\animal\usage\cabras_output\images"
# delete_images(input_path)


#使图片和xml匹配
import os
def remove_xml_without_jpg(jpg_folder,xml_folder):
    jpg_files = os.listdir(jpg_folder)
    xml_files = os.listdir(xml_folder)

    for xml_file in xml_files:
        jpg_file = xml_file.replace(".xml", ".jpg")
        if jpg_file not in jpg_files:
            os.remove(os.path.join(xml_folder, xml_file))

xml_folder = r"/mnt/nfs_105/dataset_new/gongdi/images_raw/"
jpg_folder = r"//mnt/nfs_105/dataset_new/handle_label/gongdi/labels_raw/"
remove_xml_without_jpg(xml_folder, jpg_folder)


# import os
# def remove_jpeg_without_xml(xml_folder,jpeg_folder):
#     jpeg_files = os.listdir(jpeg_folder)
#     xml_files = os.listdir(xml_folder)

#     for jpeg_file in jpeg_files:
#         xml_file = jpeg_file.replace(".jpeg",".xml")
#         if xml_file not in xml_files:
#             os.remove(os.path.join(jpeg_folder, jpeg_file))

# xml_folder = r"/mnt/nfs_105/dataset_new/handle_label/yzc_images_add/labels_raw/"
# jpeg_folder = r"/mnt/nfs_105/dataset_new/yzc_images_add/images_raw/"
# remove_jpeg_without_xml(xml_folder, jpeg_folder)


# import os
# import xml.etree.ElementTree as ET

# def process_xml_file(file_path,name_list):
#     tree = ET.parse(file_path)
#     root = tree.getroot()
    
#     for name in root.iter('name'):
#         if name.text == 'animal':
#             name.text = 'cow'
#         # if(name.text not in name_list):
#         #     print(file_path,name.text)
#         #     name_list.append(name.text)

    
#     tree.write(file_path)

# def process_folder(folder_path):
#     name_list = []
#     for root, dirs, files in os.walk(folder_path):
#         for file in files:
#             if file.endswith('.xml'):
#                 file_path = os.path.join(root, file)
#                 process_xml_file(file_path,name_list)
#     print(name_list)
# folder_path = r'/mnt/nfs_105/hnmsk/handle_label/animal_images/raw/'

# process_folder(folder_path)
