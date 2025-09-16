import os
import subprocess

# 文件夹名称列表"yzc_video"
folders = [
    "cow", "dianli", "fireSmoke", "gongdi", "handle_label", "highway",
    "ltgs", "other", "perDrone", "sheep", "soda", "visDrone",
    "yzc_images", "yzc_sr", "yzc_vague", "zengceng","yzc_video",'xn_video','xn_vague','yzc_images_add'
]
folders = [
    'yzc_vague'
]

root_path = r'/workspace/liling/data/dataset_test/'

# 循环每个文件夹名称，执行bypy download命令
for folder in folders:
    # command = f"nohup bypy download dataset_new/{folder} {root_path}{folder} > {root_path}_{folder}.log & disown"
    # command = f"nohup bypy download {folder} {root_path}{folder} > {root_path}_{folder}.log"
    command = f"nohup bypy download dataset_new/{folder} {root_path}{folder}> {root_path}{folder}.log"
    subprocess.run(command, shell=True)

print("已启动所有下载命令")



#采集文件夹
# root_path = r'/workspace/liling/data/dataset_test/caiji'
# command = f"nohup bypy download caiji {root_path}"
# subprocess.run(command, shell=True)