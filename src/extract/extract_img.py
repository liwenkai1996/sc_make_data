import cv2
import os
from multiprocessing import Pool
import numpy as np


def brenner_convolution(img):
    # 定义布伦纳算法的卷积核
    kernel = np.array([[-1], [0], [1]])

    # 使用 filter2D 函数进行卷积操作
    diff = cv2.filter2D(img.astype(np.float32), -1, kernel)

    # 计算布伦纳算子的结果
    output = np.sum(diff ** 2)

    return int(output)


def extract_frames(video_path, output_folder, name):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error opening video file {video_path}")
        return

    # 获取视频的帧率和总帧数
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    interval = 20
    # if name != '14-14-28':
    #     return

    # 逐帧读取并保存图像
    frame_index = -1
    # 设定模糊检测的阈值，可根据实际情况调整
    threshold = 1000000000  
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_index += 1
        if frame_index % interval != 0:
            continue
        # 将帧转换为灰度图用于模糊检测
        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        # 计算 Brenner 值
        # brenner_value = brenner_convolution(gray_frame)
        # # 如果 Brenner 值低于阈值，认为图像模糊，跳过保存
        # if brenner_value < threshold:
        #     continue
        # 保存帧到指定路径
        frame_path = f"{output_folder}/{name}_frame_{frame_index}.jpg"
        cv2.imwrite(frame_path, frame)
        print(name, frame_index)

    # 释放视频文件
    cap.release()


def process_videos_in_folder(video_folder, output_folder, pool_size):
    pool = Pool(pool_size)
    filenames = os.listdir(video_folder)
    pool.starmap(extract_frames, [(os.path.join(video_folder, filename), os.path.join(output_folder, os.path.splitext(filename)[0]), os.path.splitext(filename)[0]) for filename in filenames])
    pool.close()
    pool.join()


if __name__ == '__main__':
    # 指定视频文件夹路径
    video_folder = r"/home/data/scar/"
    output_folder = r"/mnt/nfs_105/dataset/p/scar_20250403/"
    pool_size = 3
    # 处理文件夹中的所有视频
    process_videos_in_folder(video_folder, output_folder, pool_size)
    