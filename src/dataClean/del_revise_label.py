'''删除修改过的标签里多于的revise标记'''


import xml.etree.ElementTree as ET
import os
import shutil

def remove_revise_tag(xml_path):
    try:
        # 解析 XML 文件
        tree = ET.parse(xml_path)
        root = tree.getroot()

        # 遍历所有 object 元素，查找 revise 标签并删除
        for obj in root.findall('object'):
            name = obj.find('name').text
            if(name=='revise'):
                print(name)
                root.remove(obj)  # 删除整个 object 元素
                print(f"删除了包含 'revise' 的 object: {xml_path}")

        # 保存修改后的 XML 文件
        tree.write(xml_path)
    except Exception as e:
        print(f"处理文件 {xml_path} 时出错: {e}")

def traverse_folder(folder_path):
    # 遍历文件夹中的所有 XML 文件
    for filename in os.listdir(folder_path):
        if filename.endswith(".xml"):
            xml_path = os.path.join(folder_path, filename)
            remove_revise_tag(xml_path)


def move_different_files(key, xml_folder1_path, xml_folder2_path, source_folder_path, target_folder_path):
    """
    根据两个XML文件夹中的文件差异，找出对应源文件夹中存在差异的文件，并将其移动到目标文件夹。

    :param key: 用于构建相关路径的标识（例如 'zengceng'）
    :param xml_folder1_path: 第一个XML文件夹路径
    :param xml_folder2_path: 第二个XML文件夹路径
    :param source_folder_path: 存放原始文件（与XML文件对应的文件，如图片文件）的源文件夹路径
    :param target_folder_path: 用于存放存在差异的文件的目标文件夹路径
    """
    xml_folder1_list = os.listdir(xml_folder1_path)
    xml_folder2_list = os.listdir(xml_folder2_path)

    # 确保目标文件夹存在，如果不存在则创建
    if not os.path.exists(target_folder_path):
        os.makedirs(target_folder_path)

    # 找出多出来的文件并移动到目标文件夹
    for root, dirs, files in os.walk(source_folder_path):
        for file in files:
            file_name_without_extension = os.path.splitext(file)[0]
            xml_file_name = file_name_without_extension + ".xml"
            if xml_file_name in xml_folder1_list and xml_file_name not in xml_folder2_list:
                source_file_path = os.path.join(source_folder_path, file)
                target_file_path = os.path.join(target_folder_path, file)
                if os.path.exists(source_file_path):
                    shutil.copy(source_file_path, target_file_path)
                    os.remove(source_file_path)
                    print(f"已将 {source_file_path} 移动到 {target_file_path}")



def move_xml_files_based_on_images(key, pack, image_base_path, xml_base_path, target_folder):
    """
    根据图片文件名，从指定的XML文件基础路径下查找对应的XML文件，并复制到指定的目标路径下。

    :param key: 用于构建相关路径的标识（例如 'crane'）
    :param pack: 用于构建相关路径的标识（例如 'zengceng'）
    :param image_base_path: 图片所在的基础路径，包含了分好的文件夹
    :param xml_base_path: XML文件所在的基础路径（所有XML文件都在这个路径下，未分文件夹）
    :param target_folder: 期望将XML文件复制到的目标文件夹路径
    """
    os.makedirs(target_folder, exist_ok=True)

    # 遍历图片所在的基础路径下的所有文件夹及文件
    for root, dirs, files in os.walk(image_base_path):
        for file in files:
            # 获取文件名（不包含后缀），用于查找对应的XML文件
            file_name_without_extension = os.path.splitext(file)[0]
            xml_file_name = file_name_without_extension + ".xml"
            xml_file_path = os.path.join(xml_base_path, xml_file_name)
            if os.path.exists(xml_file_path):
                target_path = os.path.join(target_folder, xml_file_name)
                shutil.copy(xml_file_path, target_path)
                os.remove(xml_file_path)
                print(f"已将 {xml_file_path} 移动到 {target_path}")



def remove_images_based_on_xml(image_base_path, xml_base_path):
    """
    根据XML文件的文件名，从指定的图片文件基础路径下查找对应的图片文件，并移除没有xml的这些图片文件。
    :param image_base_path: 图片所在的基础路径，包含了分好的文件夹
    :param xml_base_path: XML文件所在的基础路径（所有XML文件都在这个路径下，未分文件夹）
    """
    # 存储所有XML文件的文件名（不包含后缀）
    xml_file_names_without_ext = []

    # 遍历XML文件所在的基础路径下的所有文件
    for root, dirs, files in os.walk(xml_base_path):
        for file in files:
            if file.endswith('.xml'):
                # 获取文件名（不包含后缀）
                file_name_without_extension = os.path.splitext(file)[0]
                xml_file_names_without_ext.append(file_name_without_extension)

    # 遍历图片所在的基础路径下的所有文件夹及文件
    for root, dirs, files in os.walk(image_base_path):
        for file in files:
            # 获取图片文件名（不包含后缀）
            image_file_name_without_extension = os.path.splitext(file)[0]
            if image_file_name_without_extension not in xml_file_names_without_ext:
                image_file_path = os.path.join(root, file)
                os.remove(image_file_path)
                print(f"已移除 {image_file_path}")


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
            if file.endswith('.xml'):
                # 获取文件名（不包含后缀）
                file_name_without_extension = os.path.splitext(file)[0]
                xml_file_names_without_ext.append(file_name_without_extension)

    # 创建目标文件夹，如果不存在
    if not os.path.exists(destination_path):
        os.makedirs(destination_path)

    # 遍历图片所在的基础路径下的所有文件夹及文件
    for root, dirs, files in os.walk(image_base_path):
        for file in files:
            # 获取图片文件名（不包含后缀）
            image_file_name_without_extension = os.path.splitext(file)[0]
            if image_file_name_without_extension in xml_file_names_without_ext:
                image_file_path = os.path.join(root, file)
                destination_file_path = os.path.join(destination_path, file)
                shutil.move(image_file_path, destination_file_path)
                print(f"已移动 {image_file_path} 到 {destination_file_path}")




def add_suffix_to_xml_files(directory):
    """
    给指定目录下所有.xml文件的文件名添加_sr后缀
    :param directory: 目标目录的路径
    """
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith('.xml'):
                old_file_path = os.path.join(root, file)
                file_name_without_ext, ext = os.path.splitext(file)
                new_file_name = file_name_without_ext + "_sr" + ext
                new_file_path = os.path.join(root, new_file_name)
                os.rename(old_file_path, new_file_path)


if __name__ == "__main__":
    pack = 'yzc_video'
    key = 'crane'
    
    # folder_path = rf"/mnt/nfs_105/dataset/labels_revise/{pack}/labels_revise/"  # 替换为你的文件夹路径
    # traverse_folder(folder_path)
    
    # xml_folder1_path = rf"/mnt/nfs_105/dataset/labels_revise/{pack}/labels_raw/"
    # xml_folder2_path = rf"/mnt/nfs_105/dataset/labels_revise/{pack}/labels_revise/"
    # source_folder_path = rf"/mnt/nfs_105/dataset_new/{pack}/images_raw/"
    # target_folder_path = rf"/mnt/nfs_105/dataset_new/{pack}/images_crane/"
    # move_different_files(pack, xml_folder1_path, xml_folder2_path, source_folder_path,
    #                                                 target_folder_path)
    

    
    
    # image_base_path = rf"/mnt/nfs_105/dataset_new/{pack}/images_{key}/"
    # xml_base_path = rf"/mnt/nfs_105/dataset_new/handle_label/{pack}/labels_raw/"
    # target_folder = rf'/mnt/nfs_105/dataset_new/handle_label/{pack}/labels_{key}/'
    # move_xml_files_based_on_images(key, pack, image_base_path, xml_base_path, target_folder)
    
    # add_suffix_to_xml_files('/mnt/nfs_105/dataset/labels_revise/yzc_sr/labels_revise/')

    # image_base_path ='/mnt/nfs_105/dataset_new/xn_video/images_raw/'
    # xml_base_path = '/mnt/nfs_105/dataset_new/handle_label/xn_video/labels_raw/'
    # remove_images_based_on_xml(image_base_path, xml_base_path)
    
    
    image_base_path ='/mnt/nfs_105/dataset/zc2025040314/'
    xml_base_path = '/mnt/nfs_105/dataset/zc2025040314_xml/'
    destination_path = '/mnt/nfs_105/dataset/zc2025040314_exteact_images/'
    cut_images_based_on_xml(image_base_path, xml_base_path, destination_path)
