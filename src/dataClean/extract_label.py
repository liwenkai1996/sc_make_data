'''从标注的_gt和_pre,提取需要修改和追加在真实标签的数据上'''
import xml.etree.ElementTree as ET
from tools import iter_file_id,bbox_iou
import shutil
import os
class ExtractLabel:
    def __init__(self,
                 revise_diff_xml_folder,
                 diff_xml_folder,
                 raw_xml_folder,
                 output_xml_folder,
                 ):
        self.revise_diff_xml_folder_ = revise_diff_xml_folder  # 标注的pre_和gt_地址
        self.diff_xml_folder_ = diff_xml_folder  # 提取的pre_和gt_地址
        self.raw_xml_folder_ = raw_xml_folder  # 原始图片的xml地址
        self.output_xml_folder_ = output_xml_folder  # 输出图片xml地址
        self.iou_threhold_ = 0.5
        
        
    def read_xml_objects(self, xml_file_path):
        tree = ET.parse(xml_file_path)
        root = tree.getroot()

        objects = []
        for obj in root.findall('object'):
            name = obj.find('name').text
            bndbox = obj.find('bndbox')
            xmin = int(float(bndbox.find('xmin').text))
            ymin = int(float(bndbox.find('ymin').text))
            xmax = int(float(bndbox.find('xmax').text))
            ymax = int(float(bndbox.find('ymax').text))

            obj_info = {
                'name': name,
                'bndbox': {
                    'xmin': xmin,
                    'ymin': ymin,
                    'xmax': xmax,
                    'ymax': ymax
                },
                'ioubox':[xmin,ymin,xmax,ymax],
                'reserve': True
            }
            objects.append(obj_info)

        return objects
   
    def update_diff_objects(self,label_diff_objects,diff_objects):
        new_diff_objects = []

        for diff_obj in diff_objects:
            label_type = diff_obj['name'].split('_')[1]
            is_process = False
            for label_obj in label_diff_objects:
                iou = bbox_iou(diff_obj['ioubox'],label_obj['ioubox'])
                if(label_type=='gt'):
                    if(iou> self.iou_threhold_  and diff_obj['name']==label_obj['name']):   #保留的gt
                        new_diff_objects.append(diff_obj)
                        is_process = True
                        break
            if(label_type=='gt' and not is_process):
                diff_obj['reserve'] = False              #不需要的gt
                new_diff_objects.append(diff_obj)
                       
        for label_obj in label_diff_objects:
            label_type = label_obj['name'].split('_')[1]
            if( label_type=='pre'):
                new_diff_objects.append(label_obj)
        
        return new_diff_objects
    
    def update_raw_objects(self,raw_objects,update_diff_objects):
        new_raw_objects = []
        for raw_obj in raw_objects:     #删除gt
            for diff_obj in update_diff_objects:
                iou = bbox_iou(raw_obj['ioubox'],diff_obj['ioubox'])
                diff_name = diff_obj['name'].split('_')[0]
                label_type = diff_obj['name'].split('_')[1]
                if(iou> self.iou_threhold_  and raw_obj['name']==diff_name and label_type=='gt' and diff_obj['reserve']==False):  
                    raw_obj['reserve'] = False
                    break
            if(raw_obj['reserve']):
                new_raw_objects.append(raw_obj)
        
        for diff_obj in update_diff_objects:  #增加pre
            label_type = diff_obj['name'].split('_')[1]
            if(label_type=='pre'):
                diff_obj['name'] = diff_obj['name'].split('_')[0]
                new_raw_objects.append(diff_obj)
        return new_raw_objects
            
            
   
    def get_add_obj(self,label_diff_xml_path,diff_xml_path,raw_xml_path,output_xml_path):
        
        label_diff_objects = self.read_xml_objects(label_diff_xml_path)
        diff_objects = self.read_xml_objects(diff_xml_path)
        raw_objects = self.read_xml_objects(raw_xml_path)
        
        update_diff_objects = self.update_diff_objects(label_diff_objects,diff_objects)
        update_raw_objects = self.update_raw_objects(raw_objects,update_diff_objects)
        self.modify_and_save_xml(raw_xml_path,output_xml_path,update_raw_objects)

    def modify_and_save_xml(self,raw_xml_path, output_xml_path, objects_list):
        # 复制原始XML文件到新路径
        shutil.copyfile(raw_xml_path, output_xml_path)

        # 解析新复制的XML文件
        tree = ET.parse(output_xml_path)
        root = tree.getroot()

        # 删除原有的所有object节点
        for obj in root.findall('object'):
            root.remove(obj)

        # 将新的objects信息重新写入XML文件
        for obj_info in objects_list:
            new_obj = ET.SubElement(root, 'object')
            name = ET.SubElement(new_obj, 'name')
            name.text = obj_info['name']
            bndbox = ET.SubElement(new_obj, 'bndbox')
            xmin = ET.SubElement(bndbox, 'xmin')
            xmin.text = str(obj_info['bndbox']['xmin'])
            ymin = ET.SubElement(bndbox, 'ymin')
            ymin.text = str(obj_info['bndbox']['ymin'])
            xmax = ET.SubElement(bndbox, 'xmax')
            xmax.text = str(obj_info['bndbox']['xmax'])
            ymax = ET.SubElement(bndbox, 'ymax')
            ymax.text = str(obj_info['bndbox']['ymax'])

        # 保存修改后的XML文件
        tree.write(output_xml_path)



    def start(self):
        diff_xml_list = os.listdir(self.diff_xml_folder_)
        raw_xml_list = os.listdir(self.raw_xml_folder_)
        
        # print(rf'delete folder {self.output_xml_folder_}')
        # if os.path.exists(self.output_xml_folder_):
        #     shutil.rmtree(self.output_xml_folder_)
        # print(rf'make folder {self.output_xml_folder_}')
        # os.mkdir(self.output_xml_folder_)
        
        for idx, (file_id, file_name, file_path) in enumerate(iter_file_id(self.revise_diff_xml_folder_)):
            if file_name not in diff_xml_list or file_name not in raw_xml_list:
                print(f"文件名 {file_name} 不存在于读取结果中")
                continue
            print(rf'process {file_name}')
            # if(file_name!='0000207_00100_d_0000002.xml'):
            #     continue
            # if(idx>100):
            #     break
            label_diff_xml_path = os.path.join(self.revise_diff_xml_folder_,file_name)
            diff_xml_path =  os.path.join(self.diff_xml_folder_,file_name)
            raw_xml_path =  os.path.join(self.raw_xml_folder_,file_name)
            output_xml_path = os.path.join(self.output_xml_folder_,file_name)
            self.get_add_obj(label_diff_xml_path,diff_xml_path,raw_xml_path,output_xml_path)
            


            
if __name__ == '__main__':
    revise_diff_xml_folder = '/mnt/nfs_105/dataset/labels_revise/visDrone/labels_diff_revise/'
    diff_xml_folder = '/mnt/nfs_105/dataset/labels_revise/visDrone/labels_diff/'
    raw_xml_folder = '/mnt/nfs_105/dataset/labels_revise/handle_label/visDrone/labels_raw/'
    output_xml_folder = '/mnt/nfs_105/dataset/labels_revise/visDrone/labels_diff_revise_output/'
    EL = ExtractLabel(revise_diff_xml_folder, diff_xml_folder,
                    raw_xml_folder, output_xml_folder)
    EL.start()
