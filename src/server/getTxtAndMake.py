#将图片每三百个保存在一个文件夹
import os
import shutil
import cv2
import shutil

def copy_images(input_folder, output_folder_prefix, batch_size):
    # 获取文件夹中所有的图片文件
    image_files = [f for f in os.listdir(input_folder) if f.endswith('.jpeg')]
    total_images = len(image_files)
    
    # 计算需要创建的文件夹数量
    num_folders = total_images // batch_size
    if total_images % batch_size != 0:
        num_folders += 1
    
    # 创建文件夹
    for i in range(num_folders):
        folder_name = f"{output_folder_prefix}{i+1}"
        temp_output_folder = os.path.join(output_folder,folder_name)
        os.makedirs(temp_output_folder, exist_ok=True)
    
    # 复制图片到不同的文件夹
    for i, image_file in enumerate(image_files):
        print(image_file)
        folder_index = i // batch_size
        destination_folder = f"{output_folder_prefix}{folder_index + 1}"
        temp_output_folder = os.path.join(output_folder,destination_folder)
        shutil.copy(os.path.join(input_folder, image_file), temp_output_folder)


import aiohttp
import asyncio

async def download_file(session, url, output):
    async with session.get(url) as response:
        with open(output, 'wb') as fd:
            while True:
                chunk = await response.content.read(1024)
                if not chunk:
                    break
                fd.write(chunk)

async def run_func(url, output):
    async with aiohttp.ClientSession() as session:
        await download_file(session, url, output)


def get_data_from_txt(file_list,output_path):
    if not os.path.exists(output_path):
        os.mkdir(output_path)
    url = lambda file_path: f"http://10.0.20.105:9000/{file_path}"  
    with open(file_list, mode='r', encoding='utf-8') as f:
        lines = f.readlines()
        for idx, line in enumerate(lines):
            if idx % 100 == 0 and idx != 0:
                print(idx)
            idx += 1
            line = line.strip()
            file_name = line.split('/')[-1]
            res_path = os.path.join(output_path, file_name)
            asyncio.run(run_func(url(line), res_path))

if __name__ == "__main__":
    # 设置输入文件夹和输出文件夹前缀
    input_folder = '/mnt/nfs_105/dataset/zc2025040314/'
    output_folder = '/mnt/nfs_105/dataset_new/yzc/predict'
    output_folder_prefix = 'yzc_'
    batch_size = 300
    file_list = r'./data/dataTxt/url-zc-2025040314.txt'


    get_data_from_txt(file_list,input_folder)
    # 调用函数进行复制
    # copy_images(input_folder, output_folder_prefix, batch_size)
