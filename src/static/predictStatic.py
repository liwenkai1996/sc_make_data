"""
对predict统计的数据，根据error_cnt的数据进行提取，存储在各个数据文件下的static文件
"""
import pandas as pd
import os
import shutil



class PredictStatic:
    def __init__(self, label_folder, img_folder, csv_folder):
        self.folders_ = ['background','other','gongdi','visDrone','soda','dianli']
        self.label_folder_ = label_folder
        self.img_folder_ = img_folder
        self.csv_folder_ = csv_folder
        self.suffix_ = 'raw'  #数据存储的文件夹
        self.save_suffix_ = 'static'
        self.cnt_min_ = 1  #统计cnt_min到error_cnt_max之间所有图片数据
    
    def start(self):
        for folder in self.folders_:
            save_img_folder = os.path.join(self.img_folder_,folder,self.save_suffix_)
            save_label_folder = os.path.join(self.label_folder_,folder,self.save_suffix_)
            self.make_dir(save_img_folder)
            self.make_dir(save_label_folder)
            source_img_folder = os.path.join(self.img_folder_,folder,self.suffix_)
            source_label_folder = os.path.join(self.label_folder_,folder,self.suffix_)
            # 读取xlsx文件
            df = pd.read_excel(csv_folder, sheet_name=folder)
            error_cnt_max = max(df['error_cnt'])
            # 根据error_cnt字段筛选出file_id
            
            for idx, cnt in df['error_cnt'].items():
                print(folder,idx,cnt)
                if self.cnt_min_ <= cnt <= error_cnt_max:
                    save_img_final_folder = os.path.join(save_img_folder,str(cnt))
                    save_label_final_folder = os.path.join(save_label_folder,str(cnt))
                    
                    self.make_dir(save_img_final_folder)
                    self.make_dir(save_label_final_folder)
                    for file_name_with_extension in os.listdir(source_img_folder):
                        
                        file_name = os.path.splitext(file_name_with_extension)[0]
                        label_name_with_extension = file_name + '.xml'
                        
                        if(file_name == df['file_id'][idx]):
                            source_img_file = os.path.join(source_img_folder, file_name_with_extension)
                            destination_img_file = os.path.join(save_img_final_folder,file_name_with_extension)
                            source_label_file = os.path.join(source_label_folder, label_name_with_extension)
                            destination_label_file = os.path.join(save_label_final_folder, label_name_with_extension)
                            # 复制图片
                            shutil.copyfile(source_img_file, destination_img_file)
                            # 复制xml
                            shutil.copyfile(source_label_file, destination_label_file)
                            break
                    

    def make_dir(self, folder):
        if not os.path.exists(folder):
            os.mkdir(folder)
    


label_folder = '/mnt/nfs_105/dataset/handle_label/'
img_folder = '/mnt/nfs_105/dataset'
csv_folder = '/opt/users/lwk/sc_submit_handle/resCsv/res.xlsx'

PS = PredictStatic(label_folder, img_folder, csv_folder)
PS.start()