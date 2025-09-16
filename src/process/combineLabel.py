'''
将标注公司的标签和原始标签进行合并
1、新数据=标注公司+我们平台标注
2、老数据=历史标签减去旧标签+标注公司
'''

import os
import shutil
import xml.etree.ElementTree as ET
from typing import List, Optional

class XMLProcessor:
    """XML处理工具类，用于遍历文件夹、复制XML文件并过滤特定类别"""
    
    def __init__(self):
        self.remove_class =  ["machine", "truck"]  #要删除类别
        self.suffix = 'labels_raw'   #文件名后缀
        self.file_list = ['gongdi']
        
    def copy_remove(self, source_dir: str, dest_dir: str) -> None:

        # 确保目标目录存在
        os.makedirs(dest_dir, exist_ok=True)
        
        # 遍历源目录下的所有子文件夹
        for item in os.listdir(source_dir):
            # if(item not in self.file_list):
            #     continue
            item_path = os.path.join(source_dir, item)
            if os.path.isdir(item_path):
                labels_raw_path = os.path.join(item_path, self.suffix)
                if os.path.exists(labels_raw_path) and os.path.isdir(labels_raw_path):
                    self.copy_remove_process(labels_raw_path, item, dest_dir)
    
    def copy_remove_process(self, source_labels_raw: str, folder_name: str, dest_dir: str) -> None:
        """
        处理单个labels_raw文件夹
        
        Args:
            source_labels_raw: 源labels_raw文件夹路径
            folder_name: 父文件夹名称
            dest_dir: 目标目录路径
        """
        # 创建目标labels_raw目录
        dest_labels_raw = os.path.join(dest_dir, folder_name, self.suffix)
        os.makedirs(dest_labels_raw, exist_ok=True)
        
        # 遍历源labels_raw目录下的所有XML文件
        for xml_file in os.listdir(source_labels_raw):
            if xml_file.endswith('.xml'):
                source_xml_path = os.path.join(source_labels_raw, xml_file)
                dest_xml_path = os.path.join(dest_labels_raw, xml_file)
                
                try:
                    # 复制并处理XML文件
                    print(rf'process {xml_file}')
                    self.copy_and_filter_xml(source_xml_path, dest_xml_path)
                except Exception as e:
                    print(f"处理文件 {source_xml_path} 时出错: {e}")
    
    def copy_and_filter_xml(self, source_path: str, dest_path: str) -> None:
        """
        复制XML文件并过滤不需要的类别
        
        Args:
            source_path: 源XML文件路径
            dest_path: 目标XML文件路径
        """
        #复制
        shutil.copyfile(source_path, dest_path)
        # 解析XML文件
        tree = ET.parse(dest_path)
        root = tree.getroot()
        
        # 查找并移除不在目标类别列表中的object元素
        objects = root.findall('object')
        for obj in objects:
            name_elem = obj.find('name')
            if name_elem is not None and name_elem.text in self.remove_class:
                root.remove(obj)
                continue
            # 检查是否已存在rotation节点
            existing_rotation = obj.find('rotation')
            if existing_rotation is None:   
                # 如果不存在，创建新的rotation节点
                rotation = ET.Element('rotation')
                rotation.text = '0'
                # 将rotation节点插入到name节点之前
                if name_elem is not None:
                    # 获取name节点的索引
                    name_index = list(obj).index(name_elem)
                    # 插入到name后面
                    obj.insert(name_index, rotation)
                else:
                    # 如果没有name节点，添加到开头
                    obj.insert(0, rotation)
        self.indent_xml(root)
        # 保存修改后的XML文件
        tree.write(dest_path, encoding='utf-8', xml_declaration=True)

    def merge_xml_directories(self, primary_dir: str, secondary_dir: str, output_dir: str, fix: bool) -> None:
        """   
        合并两个目录中的XML文件，以第一个目录为准
        
        Args:
            primary_dir: 主目录路径    自己标签
            secondary_dir: 次目录路径    标注公司
            output_dir: 输出目录路径
            fix: 是否指定文件夹输入输出
        """
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)
        
        # 处理模式选择
        if not fix:
            # 递归处理子目录模式
            for item in os.listdir(primary_dir):
                primary_item_path = os.path.join(primary_dir, item)
                if not os.path.isdir(primary_item_path):
                    continue
                    
                # 获取并创建输出子目录
                output_item_path = os.path.join(output_dir, item)
                os.makedirs(output_item_path, exist_ok=True)
                
                # 处理labels_raw子目录
                self.process_labels_raw_directory(
                    os.path.join(primary_item_path, self.suffix),
                    os.path.join(secondary_dir, item, self.suffix),
                    os.path.join(output_item_path, self.suffix)
                )
        else:
            # 直接处理模式
            self.process_labels_raw_directory(primary_dir, secondary_dir, output_dir)

    def process_labels_raw_directory(self, primary_labels_raw: str, secondary_labels_raw: str, dest_labels_raw: str) -> None:
        """处理单个labels_raw目录的合并逻辑"""
        # 确保输出目录存在
        os.makedirs(dest_labels_raw, exist_ok=True)
        
        # 检查目录是否存在
        primary_exists = os.path.exists(primary_labels_raw) and os.path.isdir(primary_labels_raw)
        secondary_exists = os.path.exists(secondary_labels_raw) and os.path.isdir(secondary_labels_raw)
        
        # 情况1: 主目录不存在，次目录存在 -> 复制次目录
        if not primary_exists and secondary_exists:
            for xml_file in os.listdir(secondary_labels_raw):
                if xml_file.endswith('.xml'):
                    src_path = os.path.join(secondary_labels_raw, xml_file)
                    dest_path = os.path.join(dest_labels_raw, xml_file)
                    try:
                        shutil.copy2(src_path, dest_path)
                        print(f"复制文件: {src_path} -> {dest_path}")
                    except Exception as e:
                        print(f"复制文件 {src_path} 时出错: {e}")
            return
        
        # 情况2: 主目录存在，次目录不存在 -> 复制主目录
        if primary_exists and not secondary_exists:
            for xml_file in os.listdir(primary_labels_raw):
                if xml_file.endswith('.xml'):
                    src_path = os.path.join(primary_labels_raw, xml_file)
                    dest_path = os.path.join(dest_labels_raw, xml_file)
                    try:
                        shutil.copy2(src_path, dest_path)
                        print(f"复制文件: {src_path} -> {dest_path}")
                    except Exception as e:
                        print(f"复制文件 {src_path} 时出错: {e}")
            return
        
        # 情况3: 两个目录都存在 -> 合并处理
        if primary_exists and secondary_exists:
            # 收集两个目录中的所有XML文件
            primary_xml_files = set(f for f in os.listdir(primary_labels_raw) if f.endswith('.xml'))
            secondary_xml_files = set(f for f in os.listdir(secondary_labels_raw) if f.endswith('.xml'))
            
            # 处理主目录特有的文件 (仅复制)
            for xml_file in primary_xml_files - secondary_xml_files:
                src_path = os.path.join(primary_labels_raw, xml_file)
                dest_path = os.path.join(dest_labels_raw, xml_file)
                try:
                    shutil.copy2(src_path, dest_path)
                    print(f"复制文件: {src_path} -> {dest_path}")
                except Exception as e:
                    print(f"复制文件 {src_path} 时出错: {e}")
            
            # 处理次目录特有的文件 (新增情况)    
            # for xml_file in secondary_xml_files - primary_xml_files:
            #     src_path = os.path.join(secondary_labels_raw, xml_file)
            #     dest_path = os.path.join(dest_labels_raw, xml_file)
            #     try:
            #         shutil.copy2(src_path, dest_path)
            #         print(f"新增文件: {src_path} -> {dest_path}")
            #     except Exception as e:
            #         print(f"新增文件 {src_path} 时出错: {e}")
            
            # 处理两个目录都有的文件 (合并)
            for xml_file in primary_xml_files & secondary_xml_files:
                primary_xml_path = os.path.join(primary_labels_raw, xml_file)
                secondary_xml_path = os.path.join(secondary_labels_raw, xml_file)
                dest_xml_path = os.path.join(dest_labels_raw, xml_file)
                try:
                    self.merge_xml_files(primary_xml_path, secondary_xml_path, dest_xml_path)
                    print(f"合并文件: {primary_xml_path} + {secondary_xml_path} -> {dest_xml_path}")
                except Exception as e:
                    print(f"合并文件 {primary_xml_path} 和 {secondary_xml_path} 时出错: {e}")
    
    def merge_xml_files(self, primary_path: str, secondary_path: str, output_path: str) -> None:
        """
        合并两个XML文件，将第二个文件中的所有object节点添加到第一个文件
        
        Args:
            primary_path: 主XML文件路径
            secondary_path: 次XML文件路径
            output_path: 输出XML文件路径
        """
        shutil.copyfile(primary_path, output_path)
        # 解析主XML文件
        output_tree = ET.parse(output_path)
        output_root = output_tree.getroot()
        
        # 解析次XML文件
        secondary_tree = ET.parse(secondary_path)
        secondary_root = secondary_tree.getroot()
        
        # 从次XML中获取所有object节点
        secondary_objects = secondary_root.findall('object')
        
        # 将所有object节点添加到主XML中
        for obj in secondary_objects:
            output_root.append(obj)
        
        # 保存合并后的XML文件
        self.indent_xml(output_root)
        output_tree.write(output_path, encoding='utf-8', xml_declaration=True)
        print(f"已合并并保存文件: {output_path}")

    
    def indent_xml(self, elem, level=0):
        """
        美化XML格式，添加适当的缩进和换行
        
        Args:
            elem: XML元素
            level: 当前缩进级别
        """
        i = "\n" + level*"  "
        if len(elem):
            if not elem.text or not elem.text.strip():
                elem.text = i + "  "
            if not elem.tail or not elem.tail.strip():
                elem.tail = i
            for elem in elem:
                self.indent_xml(elem, level+1)
            if not elem.tail or not elem.tail.strip():
                elem.tail = i
        else:
            if level and (not elem.tail or not elem.tail.strip()):
                elem.tail = i


    def remove_diff_xml(self,primary_directory: str, secondary_directory: str,) -> None:
      
        
        # 文件夹列表
        # folder_list = ["ltgs", "gongdi","zengceng","yzc_video","visDrone","yzc_images"]  # 要拼接的文件夹名称列表
        
        folder_list = ["yzc_images"]

        # 收集第二个基础路径下所有XML文件的名称
     
        
        for folder_name in folder_list:
            second_folder_xmls = set()
  
            secondary_labels_path = os.path.join(secondary_directory, folder_name, self.suffix)
            
            if os.path.exists(secondary_labels_path) and os.path.isdir(secondary_labels_path):
                for filename in os.listdir(secondary_labels_path):
                    if filename.endswith(".xml"):
                        second_folder_xmls.add(filename)
        
        


            primary_labels_path = os.path.join(primary_directory, folder_name, self.suffix)
            
            if os.path.exists(primary_labels_path) and os.path.isdir(primary_labels_path):
                for filename in os.listdir(primary_labels_path):
                    if filename.endswith(".xml") and filename not in second_folder_xmls:
                        file_to_delete = os.path.join(primary_labels_path, filename)
                        try:
                            print(f"Deleting: {file_to_delete}")
                            os.remove(file_to_delete)
                        except Exception as e:
                            print(f"Error deleting {file_to_delete}: {e}")

# 使用示例
if __name__ == "__main__":

    processor = XMLProcessor()
    
    # 干掉原始truck和machine标签
    # source_directory = "/workspace/liling/data/dataset/handle_label/"  
    # destination_directory = "/workspace/data1/dataset/handle_label_clean/"  
    # processor.copy_remove(source_directory, destination_directory)    
    
    #合并标签
    # primary_directory = "/workspace/data1/dataset/handle_label_clean/"  # 替换为实际主目录路径
    # secondary_directory = "/workspace/liling/data/obb_test_dataset/handle_label/"  # 替换为实际次目录路径
    # merged_directory = "/workspace/data1/dataset/handle_label/"  # 替换为实际合并目录路径
    
    # primary_directory = "/workspace/data1/caiji/handle_label/caiji/output_jlw/labels_raw"  # 替换为实际主目录路径
    # secondary_directory = "/workspace/data1/caiji/handle_label/caiji/output_label_studio/labels_raw"  # 替换为实际次目录路径
    # merged_directory = "/workspace/data1/caiji/handle_label/caiji/labels_raw"  # 替换为实际合并目录路径
    
    primary_directory = "/home/work/liwenkai/sc_make_data/test/xml/"  # 替换为实际主目录路径
    secondary_directory = "/home/work/liwenkai/sc_make_data/test/Annotations"  # 替换为实际次目录路径
    merged_directory = "/home/work/liwenkai/sc_make_data/test/output"  # 替换为实际合并目录路径
    
    fix = True  #True指定文件夹，False遍历文件夹在拼接后缀
    processor.merge_xml_directories(primary_directory, secondary_directory, merged_directory,fix)
    
    #将第一个文件夹里不在第二个文件夹里的文件删除掉
    # primary_directory = "/workspace/data1/dataset/handle_label/"
    # secondary_directory = "/workspace/liling/data/obb_test_dataset/handle_label/"
    # processor.remove_diff_xml(primary_directory,secondary_directory)