import os
import xml.etree.ElementTree as ET


def count_boxes_in_xml(xml_file_path, exclude_classes):
    """
    计算单个 XML 文件中框体的数量，排除指定类别的框体
    :param xml_file_path: XML 文件的路径
    :param exclude_classes: 需要排除的类别列表
    :return: 框体的数量
    """
    try:
        tree = ET.parse(xml_file_path)
        root = tree.getroot()
        box_count = 0
        # 查找所有的 <object> 标签
        objects = root.findall('object')
        for obj in objects:
            name = obj.find('name')
            if name is not None and name.text not in exclude_classes:
                box_count = box_count + 1
        return box_count
    except Exception as e:
        print(f"解析 {xml_file_path} 时出错: {e}")
        return 0


def calculate_average_boxes(folder_path, exclude_classes):
    """
    计算指定文件夹中所有 XML 文件中框体的平均数量，排除指定类别的框体
    :param folder_path: 文件夹的路径
    :param exclude_classes: 需要排除的类别列表
    :return: 平均框体数量
    """
    total_boxes = 0
    xml_count = 0
    # 遍历文件夹中的所有文件
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.endswith('.xml'):
                xml_file_path = os.path.join(root, file)
                box_count = count_boxes_in_xml(xml_file_path, exclude_classes)
                total_boxes = total_boxes + box_count
                xml_count = xml_count + 1
    if xml_count == 0:
        return 0
    # 计算平均框体数量
    average_boxes = total_boxes / xml_count
    return average_boxes


if __name__ == "__main__":
    folder_path = '/mnt/nfs_105/dataset_new/handle_label/gongdi/labels_raw'
    # 替换为你要排除的类别列表
    exclude_classes = ['car','ground','head','helmet','offground','vest','safebelt']
    average_boxes = calculate_average_boxes(folder_path, exclude_classes)
    print(f"该文件夹中平均每个 XML 文件有 {average_boxes} 个框体（排除 {exclude_classes} 类别）。")