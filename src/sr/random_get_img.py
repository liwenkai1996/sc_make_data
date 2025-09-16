import os
import random
import shutil

def random_sample_images(input_folder, output_folder, sample_percent):
    # 获取输入文件夹中的所有图片文件名
    file_list = os.listdir(input_folder)
    random.shuffle(file_list)  # 随机打乱文件列表

    # 计算需要抽取的图片数量
    num_images = len(file_list)
    num_samples = int(num_images * sample_percent / 100.0)

    # 确保输出文件夹存在，如果不存在则创建
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # 随机抽取并复制图片到输出文件夹
    for i in range(num_samples):
        file_name = file_list[i]
        input_path = os.path.join(input_folder, file_name)
        output_path = os.path.join(output_folder, file_name)
        shutil.copy(input_path, output_path)
        print(f"Copied {file_name} to {output_path}")

# 示例用法
name = 'DIV2K_train_HR'
name = '4b8d772d9775f9d6eb1cf44aca850ba1_brenner'
name = '148a386f3aea47b10b3fc0322475138a_brenner'
name = 'ba0b540056881d2a53891c60cdda97e7_brenner'
name = 'bf7f01432e13425ca454a210760689a9_brenner'
name = 'safebelt_brenner'

input_folder = rf'./test/video/{name}/'  # 输入文件夹路径，包含几千张图片
output_folder = rf'/opt/users/lwk/Real-ESRGAN/datasets/yzc3/{name}/'  # 输出文件夹路径，用于存放抽样后的图片
sample_percent = 100  # 设定抽取的比例，例如10%

random_sample_images(input_folder, output_folder, sample_percent)
