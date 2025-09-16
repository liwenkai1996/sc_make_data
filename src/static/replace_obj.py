import os
import xml.etree.ElementTree as ET

def replace_obj_in_xml(folder_path, obj_to_replace, replacement_obj):
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.endswith(".xml"):
                print(file)
                file_path = os.path.join(folder_path, file)
                tree = ET.parse(file_path)
                root = tree.getroot()

                for obj in root.findall('object'):
                    name_elem = obj.find('name')
                    if name_elem.text == obj_to_replace:
                        name_elem.text = replacement_obj

                tree.write(file_path)


folder_path = '/mnt/nfs_105/xml20240716/yzc/'  # 替换为实际的文件夹路径
obj_to_replace = 'van'  # 要替换的对象
replacement_obj = 'bus'  # 替换后的对象
replace_obj_in_xml(folder_path, obj_to_replace, replacement_obj)