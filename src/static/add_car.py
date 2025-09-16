'''将visDrone数据集中原始标签的car类别加入到数据集中'''


import os
import shutil
import copy
import xml.etree.ElementTree as ET



def add_car(anno_path, raw_path, output_path):
    # Create output directory if it doesn't exist
    if not os.path.exists(output_path):
        os.makedirs(output_path)

    # Iterate through each file in anno_path
    
    fir_list = ['Bicycle']
    sec_list = ['Motor']
    for xml_file in os.listdir(anno_path):
        print(xml_file)
        anno_tree = ET.parse(os.path.join(anno_path, xml_file))
        anno_root = anno_tree.getroot()
        if os.path.exists(os.path.join(raw_path, xml_file)):
            raw_tree = ET.parse(os.path.join(raw_path, xml_file))
            raw_root = raw_tree.getroot()
            fir_objs = [obj for obj in anno_root.findall('object') if obj.find('name').text in fir_list]
            sec_objs = [obj for obj in anno_root.findall('object') if obj.find('name').text in sec_list]
            new_anno_root = copy.deepcopy(raw_root)

            for fir_obj in fir_objs:
                fir_obj.find('name').text = 'bike'
                new_anno_root.append(fir_obj)
            for sec_obj in sec_objs:
                sec_obj.find('name').text = 'electric_bike'
                new_anno_root.append(sec_obj)
                
            # for obj in root.findall('object'):
            #     # 读取边界框坐标
            #     xmin = int(float(obj.find('bndbox/xmin').text))
            #     ymin = int(float(obj.find('bndbox/ymin').text))
            #     xmax = int(float(obj.find('bndbox/xmax').text))
            #     ymax = int(float(obj.find('bndbox/ymax').text))


            # Write the new XML file to the output_path
            new_tree = ET.ElementTree(new_anno_root)
            new_tree.write(os.path.join(output_path, xml_file))

# Example usage
anno_path = '/mnt/nfs_105/dataset_new/handle_label/visDrone/old/Annotations/'
raw_path = '/mnt/nfs_105/dataset_new/handle_label/visDrone/old/labels_raw/'
output_path = '/mnt/nfs_105/dataset_new/handle_label/visDrone/old/labels_combine/'
add_car(anno_path, raw_path, output_path)



import os
import copy
import xml.etree.ElementTree as ET
from xml.etree.ElementTree import Element, SubElement

def calculate_iou(box1, box2):
    # Calculate the Intersection over Union (IoU) of two bounding boxes
    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])
    x2 = min(box1[2], box2[2])
    y2 = min(box1[3], box2[3])

    intersection = max(0, x2 - x1) * max(0, y2 - y1)
    area_box1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
    area_box2 = (box2[2] - box2[0]) * (box2[3] - box2[1])
    union = area_box1 + area_box2 - intersection

    iou = intersection / union if union > 0 else 0
    return iou

def add_car(anno_path, raw_path, output_path):
    # Create output directory if it doesn't exist
    if not os.path.exists(output_path):
        os.makedirs(output_path)

    # Iterate through each file in anno_path
    for xml_file in os.listdir(anno_path):
        print(xml_file)
        anno_tree = ET.parse(os.path.join(anno_path, xml_file))
        anno_root = anno_tree.getroot()
        if os.path.exists(os.path.join(raw_path, xml_file)):
            raw_tree = ET.parse(os.path.join(raw_path, xml_file))
            raw_root = raw_tree.getroot()
            fir_list = ['Van']
            fir_objs = [obj for obj in anno_root.findall('object') if obj.find('name').text in fir_list]
            truck_list = ['Truck']
            truck_objs = [obj for obj in anno_root.findall('object') if obj.find('name').text in truck_list]
            bus_list = ['Bus']
            bus_objs = [obj for obj in anno_root.findall('object') if obj.find('name').text in bus_list]
            new_anno_root = copy.deepcopy(raw_root)

            for fir_obj in fir_objs:
                fir_obj.find('name').text = 'car'
                new_anno_root.append(fir_obj)
            for bus_obj in bus_objs:
                bus_obj.find('name').text = 'bus'
                new_anno_root.append(bus_obj)
            for truck_obj in truck_objs:
                truck_obj.find('name').text = 'truck'
                new_anno_root.append(truck_obj)

                # Calculate IoU between new object and existing objects
                new_box = [int(float(truck_obj.find('bndbox/xmin').text)),
                           int(float(truck_obj.find('bndbox/ymin').text)),
                           int(float(truck_obj.find('bndbox/xmax').text)),
                           int(float(truck_obj.find('bndbox/ymax').text))]
                existing_boxes = [[int(float(obj.find('bndbox/xmin').text)),
                                   int(float(obj.find('bndbox/ymin').text)),
                                   int(float(obj.find('bndbox/xmax').text)),
                                   int(float(obj.find('bndbox/ymax').text))]
                                  for obj in raw_root.findall('object')]

                iou_threshold = 0.6
                for box in existing_boxes:
                    iou = calculate_iou(new_box, box)
                    if iou > iou_threshold:
                        new_anno_root.remove(truck_obj)
                        break

            # Write the new XML file to the output_path
            new_tree = ET.ElementTree(new_anno_root)
            new_tree.write(os.path.join(output_path, xml_file))

# # Example usage
# anno_path = '/mnt/nfs_105/dataset_new/handle_label/visDrone/Annotations/'
# raw_path = '/mnt/nfs_105/dataset_new/handle_label/visDrone/raw/'
# output_path = '/mnt/nfs_105/dataset_new/handle_label/visDrone/combine/'
# add_car(anno_path, raw_path, output_path)

