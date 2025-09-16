# import cv2
# import os
# import numpy as np
# from multiprocessing import Pool
# import csv


# def brenner_convolution(img):
#     # 定义布伦纳算法的卷积核
#     kernel = np.array([[-1], [0], [1]])

#     # 使用filter2D函数进行卷积操作
#     diff = cv2.filter2D(img.astype(np.float32), -1, kernel)

#     # 计算布伦纳算子的结果
#     output = np.sum(diff**2)

#     return int(output)


# def save_results(results, output_file):
#     with open(output_file, 'w') as f:
#         for result in results:
#             f.write(result + '\n')
#     print(f"Results saved to {output_file}")

# def process_file(img_file):
#     print(img_file)
#     raw_img = cv2.imread(img_file)
#     if raw_img is None:
#         return f"Error reading image {img_file}"
    
#     gray_img = cv2.cvtColor(raw_img, cv2.COLOR_BGR2GRAY)
#     output = brenner_convolution(gray_img)
#     return f'file = {os.path.basename(img_file)} \t out = {output}'


# def main():
#     # name = '4b8d772d9775f9d6eb1cf44aca850ba1'
#     # name = '148a386f3aea47b10b3fc0322475138a'
#     # name = 'ba0b540056881d2a53891c60cdda97e7'
#     # name = 'bf7f01432e13425ca454a210760689a9'
#     # root_path = rf'/home/data/sr/raw/frame/{name}/'
    
    
#     name = 'gongdi'
#     name = 'yzc_add_new'
#     name = 'yzc'
#     name = 'zengceng'
#     root_path = rf'/home/data/sr/raw/{name}/'
#     img_files = [os.path.join(root_path, file) for file in os.listdir(root_path)]

#     # 创建一个进程池
#     with Pool(processes=100) as pool:  # 可以根据你的机器性能调整进程数
#         results = pool.map(process_file, img_files)
        
#         # 打印或存储结果
#         for result in results:
#             print(result)
#              # 保存结果到文件
#         save_results(results, rf'/home/data/sr/brennerLog/{name}_output_results.log')

# if __name__ == '__main__':
#     main()


import cv2
import os
import numpy as np
from multiprocessing import Pool
import csv

def brenner_convolution(img):
    # 定义布伦纳算法的卷积核
    kernel = np.array([[-1], [0], [1]])

    # 使用filter2D函数进行卷积操作
    diff = cv2.filter2D(img.astype(np.float32), -1, kernel)

    # 计算布伦纳算子的结果
    output = np.sum(diff**2)

    return int(output)

def save_results(results, output_file):
    with open(output_file, 'w', newline='') as f:
        writer = csv.writer(f)
        # 不再写入表头
        for result in results:
            output_parts = result.split('\t')
            file_name = output_parts[0]
            output = output_parts[1]
            writer.writerow([file_name, output])
    print(f"Results saved to {output_file}")

def process_file(img_file):
    print(img_file)
    raw_img = cv2.imread(img_file)
    if raw_img is None:
        return f"Error reading image {img_file}"

    gray_img = cv2.cvtColor(raw_img, cv2.COLOR_BGR2GRAY)
    output = brenner_convolution(gray_img)
    return f'{os.path.basename(img_file)}\t{output}'

def main():
    # name = '4b8d772d9775f9d6eb1cf44aca850ba1'
    # name = '148a386f3aea47b10b3fc0322475138a'
    # name = 'ba0b540056881d2a53891c60cdda97e7'
    # name = 'bf7f01432e13425ca454a210760689a9'
    # root_path = rf'/home/data/sr/raw/frame/{name}/'

    # name = 'gongdi'
    # name = 'zengceng'
    # name = 'yzc_add_new'
    # name = 'yzc'
    # name = 'zengceng_add_new'
    # name = 'yzc_2024082718'
    name = 'zc_2024082718'
    root_path = rf'/home/data/sr/raw/{name}/'
    img_files = [os.path.join(root_path, file) for file in os.listdir(root_path)]

    # 创建一个进程池
    with Pool(processes=100) as pool:  # 可以根据你的机器性能调整进程数
        results = pool.map(process_file, img_files)

        # 打印或存储结果
        for result in results:
            print(result)
        # 保存结果到文件
        save_results(results, rf'/home/data/sr/brennerLog/{name}_brenner_outputs.csv')

if __name__ == '__main__':
    main()