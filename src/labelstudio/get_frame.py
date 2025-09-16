import cv2
import os
import random
from multiprocessing import Pool
def extract_frames(video_path, output_folder, name):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error opening video file {video_path}")
        return

    # 获取视频的帧率和总帧数
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    seed = random.randint(0, fps)  #加个随机种子，避免每次都从0帧开始获取
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    # if(name!='20250208_09-31-18_0046_to_0533'):
    #     return
    # 逐帧读取并保存图像
    frame_index = -1
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_index += 1
        if (frame_index + seed) % fps != 0:
            continue
        # 保存帧到指定路径
        frame_path = f"{output_folder}/{name}_frame_{frame_index}.jpeg"
        cv2.imwrite(frame_path, frame)
        print(name,frame_index)
    # 释放视频文件
    cap.release()



def process_videos_in_folder(video_folder, output_folder,pool_size):
    pool = Pool(pool_size)
    filenames = os.listdir(video_folder)
    pool.starmap(extract_frames, [(os.path.join(video_folder,filename), os.path.join(output_folder,os.path.splitext(filename)[0]),os.path.splitext(filename)[0]) for filename in filenames])
    pool.close()
    pool.join()


if __name__ == '__main__':
    # 指定视频文件夹路径
    video_folder = r"/mnt/nfs_105/dataset/xn/live_crop/"
    output_folder = r"/mnt/nfs_105/dataset/xn/live_images"
    pool_size = 20
    # 处理文件夹中的所有视频
    process_videos_in_folder(video_folder, output_folder, pool_size)
