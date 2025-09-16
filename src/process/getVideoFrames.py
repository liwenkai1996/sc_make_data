import cv2
import os
from multiprocessing import Pool
def extract_frames(video_path, output_folder, name):
    # if(name!="DJI_20250606141532_0002_V"):
    #     return
    
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error opening video file {video_path}")
        return

    # 获取视频的帧率和总帧数
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    interval = fps * 2 #2秒一张
    # 逐帧读取并保存图像
    frame_index = -1
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_index += 1
        # if frame_index<5600 or frame_index > 6500:
        #     continue
        if frame_index % interval != 0:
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
    video_folder = r"/mnt/nfs_105/dataset/project/hzzy/20250609/video/"
    output_folder = r"/mnt/nfs_105/dataset/project/hzzy/20250609/frame/"
    pool_size  =20
    # 处理文件夹中的所有视频
    process_videos_in_folder(video_folder, output_folder, pool_size)
