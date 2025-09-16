from dataclasses import dataclass, field
import pickle
from tools import *
from typing import NamedTuple, List
import pickle

@dataclass
class ResCompare:
    # 这里假设ResCompare类有合适的属性定义，比如pre_label和gt_label等，根据实际情况可能需要补充完整
    pass


@dataclass
class DiffInfo:
    img_name: str
    xml_name: str
    compare_pass: int = 0
    compare_failed: int = 0
    gt_failed: List[ResCompare] = field(default_factory=list)
    pre_failed: List[ResCompare] = field(default_factory=list)


def filter_diff_info(data_dict, focus):
    filtered_data_dict = {}
    for key, item_all in data_dict.items():
        filtered_data_dict[key] =[]
        
        for item in item_all:
            compare_pass = item.compare_pass
            compare_failed = item.compare_failed
            gt_failed = []
            for gt in item.gt_failed:
                if gt.pre_label not in focus:
                    compare_pass += 1
                    compare_failed -= 1
                else:
                    gt_failed.append(gt)
            pre_failed = []
            for pre in item.pre_failed:
                if pre.gt_label not in focus:
                    compare_pass += 1
                    compare_failed -= 1
                else:
                    pre_failed.append(pre)

            item.compare_pass = compare_pass
            item.compare_failed = compare_failed
            item.gt_failed = gt_failed
            item.pre_failed = pre_failed

            if compare_failed > 0:
                filtered_data_dict[key].append(item)
        print(rf'key:{key},label_class:{focus},total:{len(item_all)},extract:{len(filtered_data_dict[key])}')
    return filtered_data_dict


def load_data_dict(path):
    data_dict = {}
    for file_id, file_name, file_path in iter_file_id(path):
        if file_name.endswith('res'):
            with open(file_path, 'rb') as f:
                pickle_data = pickle.load(f)
                data_dict[file_id] = pickle_data
    return data_dict


def create_xml_from_rescompares(diff_info: DiffInfo, root_path: str, output_file: str, ignore: List=None):
    import xml.etree.ElementTree as ET
    import xml.dom.minidom
    import cv2

    def prettify(elem):
        """返回一个漂亮打印的XML字符串用于元素."""
        rough_string = ET.tostring(elem, 'utf-8')
        reparsed = xml.dom.minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ")

    root = ET.Element("annotations")

    # 添加图像基本信息
    ET.SubElement(root, "folder").text = './images_select'
    ET.SubElement(root, "filename").text = f'images_select/{diff_info.img_name}'
    ET.SubElement(root, "path").text = f'./images_select/{diff_info.img_name}'

    source = ET.SubElement(root, "source")
    ET.SubElement(source, "database").text = "Unknown"

    size = ET.SubElement(root, "size")
    # 读取图片
    img = cv2.imread(os.path.join(root_path, diff_info.img_name))
    if img is not None:
        h, w, d = img.shape
        ET.SubElement(size, "width").text = str(w)
        ET.SubElement(size, "height").text = str(h)
        ET.SubElement(size, "depth").text = str(d)
    else:
        print(f"Warning: Unable to read image at {diff_info.img_name}")
    
    ET.SubElement(root, "segmented").text = "0"

    for res_compare in diff_info.gt_failed:
        if ignore:
            if res_compare.pre_label in ignore: continue
        object_elem = ET.SubElement(root, "object")
        ET.SubElement(object_elem, "name").text = res_compare.pre_label + "_pre"
        bndbox = ET.SubElement(object_elem, "bndbox")
        ET.SubElement(bndbox, "xmin").text = str(res_compare.pre_box[0])
        ET.SubElement(bndbox, "ymin").text = str(res_compare.pre_box[1])
        ET.SubElement(bndbox, "xmax").text = str(res_compare.pre_box[2])
        ET.SubElement(bndbox, "ymax").text = str(res_compare.pre_box[3])

    for res_compare in diff_info.pre_failed:
        if ignore:
            if res_compare.gt_label in ignore: continue
        object_elem = ET.SubElement(root, "object")
        ET.SubElement(object_elem, "name").text = res_compare.gt_label + "_gt"
        bndbox = ET.SubElement(object_elem, "bndbox")
        ET.SubElement(bndbox, "xmin").text = str(res_compare.gt_box[0])
        ET.SubElement(bndbox, "ymin").text = str(res_compare.gt_box[1])
        ET.SubElement(bndbox, "xmax").text = str(res_compare.gt_box[2])
        ET.SubElement(bndbox, "ymax").text = str(res_compare.gt_box[3])
    
    # 生成美化后的XML字符串
    formatted_xml = prettify(root)
    # 写入到文件
    with open(output_file, 'w') as f:
        f.write(formatted_xml)

    # # 将构建的XML树写入文件
    # tree = ET.ElementTree(root)
    # tree = prettify(tree)
    # tree.write(output_file)

if __name__ == "__main__":
    data_dict = load_data_dict(r'/home/work/liwenkai/sc_make_data/src/datasets_tools/diff_res')

    focus = ['machine', 'car', 'truck', 'crane']
    focus = ['car']
    filtered_data_dict = filter_diff_info(data_dict, focus)

    yzc_sr = filtered_data_dict.get('yzc_sr_iter_diff', None)

    cow = filtered_data_dict.get('cow_iter_diff', None)
    sheep = filtered_data_dict.get('sheep_iter_diff', None)
    dianli = filtered_data_dict.get('dianli_iter_diff', None)
    soda = filtered_data_dict.get('soda_iter_diff', None)
    gongdi = filtered_data_dict.get('gongdi_iter_diff', None)
    other = filtered_data_dict.get('other_iter_diff', None)
    highway = filtered_data_dict.get('highway_iter_diff', None)
    visDrone = filtered_data_dict.get('visDrone_iter_diff', None)
    yzc_images = filtered_data_dict.get('yzc_images_iter_diff', None)

    perDrone = filtered_data_dict.get('perDrone_iter_diff', None)
    yzc_vague = filtered_data_dict.get('yzc_vague_iter_diff', None)
    zengceng = filtered_data_dict.get('zengceng_iter_diff', None)
    yzc_video_crop = filtered_data_dict.get('yzc_video_crop_iter_diff', None)
    ltgs = filtered_data_dict.get('ltgs_iter_diff', None)
    yzc_sr = filtered_data_dict.get('yzc_sr_iter_diff', None)