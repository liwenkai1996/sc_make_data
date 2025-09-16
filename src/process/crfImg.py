from abc import ABC, abstractmethod
import os
import cv2
import subprocess
import re
from typing import Dict, List, Tuple
from collections import defaultdict
import xml.etree.ElementTree as ET
import sys
sys.path.append('./src')
from tools.imgTools import get_exif
from multiprocessing import Pool, Manager
import shutil


'''
将高清图片变成流的模式再变为直播处理

'''

class ImageFile:
    def __init__(self, rel_path, full_path, w,  h):
        self.rel_path: str = rel_path
        self.full_path: str = full_path
        self.w = w
        self.h = h
        self.target_width = w
        self.target_height = h


class ImageBatchProcessor(ABC):
    
    def __init__(self, 
                 input_dir: str, 
                 input_tag_dir: str = '', 
                 output_dir: str = '', 
                 output_tag_dir: str = '',
                 img_type: str = 'adapt', 
                 fps = 25, crf = 23, limit = -1):
        self.input_dir = input_dir
        self.input_tag_dir = input_tag_dir
        self.output_dir = output_dir
        self.output_tag_dir = output_tag_dir
        self.pool_size_ = 48
        self.img_type = img_type  #list adapt   #判断怎么校验变焦图片
        
        
        if self.output_dir == '':
            self.output_dir = self.input_dir + '_output'
            
        if self.output_tag_dir == '':
            self.output_tag_dir = self.input_tag_dir + '_output'
        self.fps = fps
        self.crf = crf
        self.limit = limit

    def apply(self):
        # 扫描输入目录
        print("扫描输入目录")
        imageFiles = self.scan_input_directory()
        if not imageFiles:
            print("错误: 输入目录中没有可处理的图片")
            return
        print(f"扫描输入文件数量: {len(imageFiles)}")
        # 删除已存在的输出目录(如果存在)
        if os.path.exists(self.output_dir):
            print(f"删除已存在的输出目录: {self.output_dir}")
            shutil.rmtree(self.output_dir)
            
        if os.path.exists(self.output_tag_dir):
            print(f"删除已存在的标签输出目录: {self.output_tag_dir}")
            shutil.rmtree(self.output_tag_dir)

        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.output_tag_dir, exist_ok=True)
        
        print("图片文件分组")
        group_files = self.groupFiles(imageFiles)
        
        self.show_preprocess_stats(group_files)

        # 用户确认
        # confirm = input("是否继续处理？(y/n) ").lower()
        # if confirm != 'y':
        #     print("操作已取消")
        #     return
        
        for name, files in group_files.items():
            if len(files) == 0:
                continue
            
            print("生成视频")
            video_file,filelist = self.generate_video(name, files)

            print("提取图片")
            self.extract_images(name, files, video_file)
            
            print("处理标签")
            self.generate_tags(name, files)
        
        
        print(f"\n处理完成！共处理 {len(imageFiles)} 张图片")
        for f in [filelist, video_file]:
                if os.path.exists(f):
                    os.remove(f)
        
        
        
        
    def modify_bndbox(self, input_path, output_path, modify_rule):
        """修改XML中object的bndbox坐标并保存
        
        Args:
            input_path: 输入XML路径
            output_path: 输出XML路径
            modify_rule: 修改规则函数，接收bndbox字典，返回新字典
        """
        try:
            tree = ET.parse(input_path)
            root = tree.getroot()
        
            # 遍历所有object节点
            for obj in root.findall('object'):
                bndbox = obj.find('bndbox')
                if bndbox is None:
                    continue
                
                # 提取当前坐标值
                current = {child.tag: int(float(child.text)) for child in bndbox}
                
                # 应用修改规则
                new_coords = modify_rule(current)
                
                # 更新XML节点
                for coord in ['xmin', 'ymin', 'xmax', 'ymax']:
                    node = bndbox.find(coord)
                    node.text = str(new_coords[coord])
            
            # 保持原格式保存（需手动添加XML声明）
            with open(output_path, 'wb') as f:
                f.write(b'<?xml version="1.0" encoding="utf-8"?>\n')
                tree.write(f, encoding='utf-8', xml_declaration=False)
        except Exception as e:
            print('异常', e)
        finally:
            pass

    def groupFiles(self, imageFiles: List[ImageFile]) -> Dict[str, List[ImageFile]]:
        return {"default": imageFiles}

    def show_preprocess_stats(self, groupFiles: Dict[str, List[ImageFile]]):
        for name, files in groupFiles.items():
            print(f'{name}: {len(files)}')

    @abstractmethod
    def generate_video(self, name: str, imageFiles: List[ImageFile]) -> str:
        pass

    @abstractmethod
    def generate_tags(self, name: str, imageFiles: List[ImageFile]):
        pass

    def extract_images(self, name: str, imageFiles:List[ImageFile], video_file: str):
        # 提取帧到输出目录
        cap = cv2.VideoCapture(video_file)
        for imageFile in imageFiles:
            ret, frame = cap.read()
            if not ret:
                break
            
            shape = frame.shape
            
            output_path = os.path.join(self.output_dir, imageFile.rel_path)
            imageFile.target_width = shape[0]
            imageFile.target_height = shape[1]
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # 保持原始格式
            cv2.imwrite(output_path, frame)
            # ext = os.path.splitext(imageFile.rel_path)[1].lower()
            # params = [cv2.IMWRITE_JPEG_QUALITY, 95] if ext in ('.jpg', '.jpeg') else []
            # cv2.imwrite(output_path, frame, params)
        
        cap.release()

    def natural_sort_key(self, s: str) -> list:
        """自然排序键（支持含数字的文件名）"""
        return [int(text) if text.isdigit() else text.lower() 
                for text in re.split(r'(\d+)', s)]

    def is_zoom(self, image_path: str, file: str):
        wide_list = ['DJI_20250331162530_0014_V','DJI_20250401105419_0005_V','DJI_20250401105448_0006_V','DJI_20250325170834_0001_V',
             'DJI_20250325171223_0002_V','DJI_20250325171612_0003_V','DJI_20250325172214_0001_V','DJI_20250325172603_0002_V',
             'DJI_20250325172952_0003_V','DJI_20250325173340_0004_V','DJI_20250326151229_0004_V','DJI_20250326151313_0005_V',
             'DJI_20250326162034_0004_V','DJI_20250326162122_0005_V','DJI_20250326162204_0006_V','DJI_20250326162326_0007_V',
             'DJI_20250326162418_0008_V','org_9bdbc361e4fb04da_1742806954000','org_9960d88a891126f7_1742807110000']
        if(self.img_type == 'adapt'):
            exif = get_exif(image_path)
            focalLength = float(exif['FocalLength'])
            if(focalLength>15):
                return True
            else:
                return False
        elif(self.img_type == 'list'):  #列表里都是包含广角的
            file_id = '.'.join(file.split('.')[:-1])
            name = '_'.join(file_id.split('_')[:-2])
            if(name in wide_list):
                return False
            else:
                return True




    def get_image_info(self, image_path: str, file: str) -> Tuple[int, int]:
        """获取图片分辨率并返回 (width, height)"""
        
        
        #适配多种类型，图片里是广角的，视频里是广角的
        try:
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError("无法读取图片")
            if not self.is_zoom(image_path,file):
                return (0,0)
                
            return img.shape[1], img.shape[0]  # (width, height)
        except Exception as e:
            print(f"警告: 跳过无法读取的文件 {image_path} ({str(e)})")
            return (0, 0)

    def scan_process(self, shared_dict, root, file):
        # if(file!="DJI_20250331162530_0014_V_frame_0.jpg"):
        #     return None
        
        
        if file.lower().endswith(('.jpg', '.jpeg', '.png','.JPG','.PNG')):
            # 使用共享计数器
            with shared_dict['lock']:
                shared_dict['count'] += 1
                count = shared_dict['count']
                if count % 10 == 0:
                    print(f"进度: {count}")
            
            full_path = os.path.join(root, file)
            res = self.get_image_info(full_path, file)
            if res != (0, 0):
                rel_path = os.path.relpath(full_path, self.input_dir)
                return ImageFile(rel_path, full_path, res[0], res[1])
        return None

    def scan_input_directory(self) -> List[ImageFile]:
        """扫描目录并返回按分辨率分组的图片列表"""
        with Manager() as manager:
            # 创建共享字典来保存计数器和锁
            shared_dict = manager.dict()
            shared_dict['count'] = 0
            shared_dict['lock'] = manager.Lock()
            
            ret = []
            for root, _, files in os.walk(self.input_dir):
                all_file_list = sorted(files, key=self.natural_sort_key)
                if self.limit > 0 and self.limit < len(all_file_list):
                    file_list = all_file_list[:self.limit]
                else:
                    file_list = all_file_list
                
                with Pool(self.pool_size_) as pool:
                    # 使用imap有序返回结果，保持原顺序
                    results = pool.starmap(
                        self.scan_process, 
                        [(shared_dict, root, file) for file in file_list]
                    )
                    # 过滤掉None结果并添加到ret列表
                    ret.extend([res for res in results if res is not None])
            
            # 更新主进程中的计数器（可选）
            self.images_count = shared_dict['count']
            return ret

    def create_filelist(self, imageFiles: List[ImageFile], output_file, fps = 25):
        # 写入 filelist.txt
        with open(output_file, "w") as f:
            for imageFile in imageFiles:
                image_path = imageFile.rel_path
                f.write(f"file '{image_path}'\n")
                f.write(f"duration {1 / fps}\n")
        print(f"已生成 {output_file}")

# 使用最大图片宽高作为目标视频宽高，然后输出图片
class ImageBatchProcessorV1(ImageBatchProcessor):
    
    def generate_tags(self, name: str, imageFiles: List[ImageFile]):
        pass

    def show_preprocess_stats(self, groupFiles: Dict[str, List[ImageFile]]):
        for name, files in groupFiles.items():
            print(f'{name}: {len(files)}')
            width = -1
            height = -1
            for imageFile in files:
                if width < imageFile.w:
                    width = imageFile.w
                if height < imageFile.h:
                    height = imageFile.h
            print(f"获取最大分辨率: {width}x{height}")

    def generate_video(self, name: str, imageFiles: List[ImageFile]) -> str:

        target_width, target_height = self.getMaxWH(imageFiles=imageFiles)

        # 生成临时文件名
        filelist = os.path.join(self.input_dir, f"filelist.txt")
        self.create_filelist(imageFiles, filelist)

        temp_video = os.path.join(self.output_dir, f"video.mp4")
        
        try:
            
            # 生成视频
            ffmpeg_cmd = [
                'ffmpeg',
                '-f', 'concat',
                '-safe', '0',
                '-i', filelist,
                '-c:v', 'libx264',
                '-crf', str(self.crf),   # 设置 CRF 值
                # '-vf', f'scale={target_width}:-2',
                '-vf', f"scale=w={target_width}:h={target_height}:force_original_aspect_ratio=decrease,pad={target_width}:{target_height}:0:0:color=black",
                '-pix_fmt', 'yuv420p',
                '-y',
                temp_video
            ]
            print(f"cmd: {' '.join(ffmpeg_cmd)}")
            # subprocess.run(ffmpeg_cmd, check=True, capture_output=True)
            # 实时打印输出信息（兼容 Windows/Linux）
            with subprocess.Popen(
                ffmpeg_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,  # 合并输出流
                universal_newlines=True,
                bufsize=1
            ) as proc:
                for line in proc.stdout:
                    print(line, end='')  # 实时打印每一行输出

            if proc.returncode != 0:
                raise subprocess.CalledProcessError(proc.returncode, ffmpeg_cmd)
            
        finally:
            pass
            # 清理临时文件
            # for f in [filelist, temp_video]:
            #     if os.path.exists(f):
            #         os.remove(f)
        return temp_video,filelist

    def getMaxWH(self, imageFiles: List[ImageFile]) -> Tuple[int, int]:
        width = -1
        height = -1
        for imageFile in imageFiles:
            if width < imageFile.w:
                width = imageFile.w
            if height < imageFile.h:
                height = imageFile.h
        print(f"获取最大分辨率: {width}x{height}")
        return (width, height)

class ImageBatchProcessorV2(ImageBatchProcessor):
    
    def __init__(self, 
                 input_dir, 
                 input_tag_dir: str = '', 
                 output_dir: str = '', 
                 output_tag_dir: str = '', 
                 img_type: str = 'adapt',
                 fps = 25, crf = 23, limit = -1, target_width = 1920):
        super().__init__(input_dir, input_tag_dir, output_dir, output_tag_dir, img_type, fps, crf, limit)
        self.target_width = target_width

    def groupFiles(self, imageFiles: List[ImageFile]) -> Dict[str, List[ImageFile]]:
        ret = {
            'small': [],
            'big': []
        }
        for imageFile in imageFiles:
            if imageFile.w >= self.target_width:
                ret['big'].append(imageFile)
            else:
                ret['small'].append(imageFile)
        return ret

    def generate_tags(self, name: str, imageFiles: List[ImageFile]):
        # self.modify_bndbox()
        for imageFile in imageFiles:
            pos = imageFile.rel_path.rindex('.')
            input_tag = imageFile.rel_path[0:pos] + ".xml"
            output_tag = os.path.join(self.output_tag_dir, input_tag)
            input_tag = os.path.join(self.input_tag_dir, input_tag)
            
            ratio = imageFile.target_width / imageFile.w
            
            self.modify_bndbox(
                input_path=input_tag, 
                output_path=output_tag, 
                modify_rule=lambda coords: {
                'xmin': int(float(coords['xmin']) * ratio),
                'xmax': int(float(coords['xmax']) * ratio),
                'ymin': int(float(coords['ymin']) * ratio),
                'ymax': int(float(coords['ymax']) * ratio)
            })

    def generate_video(self, name: str, imageFiles: List[ImageFile]) -> str:

        target_width = self.target_width

        # 生成临时文件名
        filelist = os.path.join(self.input_dir, f"filelist_{name}.txt")
        self.create_filelist(imageFiles, filelist)

        temp_video = os.path.join(self.output_dir, f"video_{name}.mp4")
        
        try:
            
            # scale_vf = f'scale={target_width}:-2'
            
            scale_vf = f"scale=w={target_width}:h={target_width}:force_original_aspect_ratio=decrease,pad={target_width}:{target_width}:0:0:color=0x727272"
            # 生成视频
            ffmpeg_cmd = [
                'ffmpeg',
                '-f', 'concat',
                '-safe', '0',
                '-i', filelist,
                '-c:v', 'libx264',
                '-crf', str(self.crf),   # 设置 CRF 值
                # '-vf', f'scale={target_width}:-2',
                '-vf', scale_vf,
                '-pix_fmt', 'yuv420p',
                '-y',
                temp_video
            ]
            print(f"cmd: {' '.join(ffmpeg_cmd)}")
            # subprocess.run(ffmpeg_cmd, check=True, capture_output=True)
            # 实时打印输出信息（兼容 Windows/Linux）
            with subprocess.Popen(
                ffmpeg_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,  # 合并输出流
                universal_newlines=True,
                bufsize=1
            ) as proc:
                for line in proc.stdout:
                    print(line, end='')  # 实时打印每一行输出

            if proc.returncode != 0:
                raise subprocess.CalledProcessError(proc.returncode, ffmpeg_cmd)
            
        finally:
            pass
            # 清理临时文件
            # for f in [filelist, temp_video]:
            #     if os.path.exists(f):
            #         os.remove(f)
        return temp_video,filelist

    def getMaxWH(self, imageFiles: List[ImageFile]) -> Tuple[int, int]:
        width = -1
        height = -1
        for imageFile in imageFiles:
            if width < imageFile.w:
                width = imageFile.w
            if height < imageFile.h:
                height = imageFile.h
        print(f"获取最大分辨率: {width}x{height}")
        return (width, height)



# 使用示例
if __name__ == "__main__":
    
    img_type='list'  # list 指定列表不要   adapt 自适应读取图片丢弃  #判断怎么校验变焦图片

    # key_list = ['ltgs','gongdi','zengceng','yzc_images','yzc_images_add']
    # # key = 'yzc_images'  
    # for key in key_list:
    #     ImageBatchProcessorV2(
    #         input_dir=rf"/workspace/liling/data/dataset/{key}/images_raw",
    #         input_tag_dir=rf'/workspace/data1/dataset/handle_label/{key}/labels_raw',
    #         output_dir=rf"/workspace/liling/data/dataset/{key}/images_vague", 
    #         output_tag_dir=rf'/workspace/data1/dataset/handle_label/{key}/labels_vague',
    #         img_type = img_type,
    #         fps=25, crf=31, limit=-1).apply(
    #     )
    
    
    key = 'caiji'  
    ImageBatchProcessorV2(
        input_dir=rf"/workspace/data1/caiji/{key}/images_raw",
        input_tag_dir=rf'/workspace/data1/caiji/handle_label/{key}/labels_raw',
        output_dir=rf"/workspace/data1/caiji/{key}/images_vague", 
        output_tag_dir=rf'/workspace/data1/caiji/handle_label/{key}/labels_vague',
        img_type = img_type,
        fps=25, crf=31, limit=-1).apply(
    )