import cv2
import os
from multiprocessing import Pool

# 定义视频及其对应的帧区间
# 格式: {视频文件名: [[开始帧1, 结束帧1], [开始帧2, 结束帧2], ...]}
video_frame_ranges = {
    'ssz_20250630': [[2009, 2820], [4196, 5002], [6130, 6380]],
    "4e59bc9ce8c7a6906cc6f49c2de4a9ac":[[0,160],[910,1180],[3829,3991],[5422,5720]],
    "62e6d2215f926ca059d360fc7eac922c":[[2241,2346],[2624,2746],[3271,3537],[4247,4509],[7724,7979],[9629,10133]],
    "72349d2743c2dda05d7a740d40a58322": [[0,180],[739,848],[3094,3291],[8246,8500]], 
    "b870a3084cd62339196e383139cd32f3":[[2038,2781],[4100,5073],[5846,6033]],
    "bee82b6d2129e7ec7898de7162e73a37":[[0,143],[4036,4206],[4487,4637],[8180,8441],[8683,8794],[9986,10236]],
    "DJI_20250701110916_0348_V":[[536,693],[1712,1804],[1944,2011]],
    "DJI_20250701120136_0117_V":[[5387,5578],[6714,6760]],
    "DJI_20250701120720_0232_V":[[343,490],[2716,3367]],
    "DJI_20250701125119_0001_V":[],  #无
    "DJI_20250701125703_0117_V":[], #无
    "DJI_20250701130247_0233_V":[],  #无
    "DJI_20250701141013_0001_V":[[2357,3017],[3455,3630],[3914,4700]],
    "DJI_20250701141557_0002_V":[[5789,6250],[6915,7314]]
}   

def extract_frames(video_path, output_folder, name):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    # 检查视频是否在帧范围配置中
    if name not in video_frame_ranges:
        print(f"视频 {name} 没有配置帧范围，跳过处理")
        return
    
    frame_ranges = video_frame_ranges[name]
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"Error opening video file {video_path}")
        return

    # 获取视频的总帧数
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    print(f"处理视频: {name}, 帧率: {fps:.2f}fps, 总帧数: {total_frames}")
    
    # 处理每个帧区间
    for start_frame, end_frame in frame_ranges:
        # 验证帧范围有效性
        if start_frame < 0:
            start_frame = 0
        if end_frame > total_frames:
            end_frame = total_frames
        if start_frame >= end_frame:
            print(f"无效的帧范围 [{start_frame}, {end_frame}]，跳过")
            continue
        
        print(f"截取帧范围: {start_frame}-{end_frame}")
        
        # 设置读取位置到开始帧
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
        current_frame = start_frame
        
        while current_frame <= end_frame:
            ret, frame = cap.read()
            if not ret:
                print(f"读取帧失败，当前帧: {current_frame}")
                break
                
            # 保存帧到指定路径（每2秒保存一帧）
            interval = int(fps * 2)  # 计算2秒对应的帧数
            if (current_frame - start_frame) % interval == 0:
                frame_path = f"{output_folder}/{name}_frame_{current_frame}.jpg"
                cv2.imwrite(frame_path, frame)
                print(f"保存帧: {name} 第{current_frame}帧")
                
            current_frame += 1
    
    # 释放视频文件
    cap.release()

def process_videos_in_folder(video_folder, output_folder, pool_size):
    pool = Pool(pool_size)
    filenames = os.listdir(video_folder)
    
    # 只处理配置了帧范围的视频
    valid_filenames = [
        filename for filename in filenames 
        if os.path.splitext(filename)[0] in video_frame_ranges
    ]
    
    tasks = [
        (
            os.path.join(video_folder, filename),
            # os.path.join(output_folder, os.path.splitext(filename)[0]),
            os.path.join(output_folder),
            os.path.splitext(filename)[0]
        ) 
        for filename in valid_filenames
    ]
    
    pool.starmap(extract_frames, tasks)
    pool.close()
    pool.join()

if __name__ == '__main__':
    # 指定视频文件夹路径
    video_folder = r"/mnt/nfs_105/ai/lmf/liwenkai/dljc/20250701/"
    output_folder = r"/home/work/liwenkai/sc_make_data/error/"
    pool_size = 15
    
    # 处理文件夹中的所有视频
    process_videos_in_folder(video_folder, output_folder, pool_size)