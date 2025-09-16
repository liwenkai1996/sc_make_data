import cv2
import os
def extract_frames(video_path, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error opening video file {video_path}")
        return

    # 获取视频的帧率和总帧数
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    # 逐帧读取并保存图像
    frame_index = -1
    start_index = 0
    end_index = 100
    stride = 1
    while True:
        ret, frame = cap.read()
        frame_index += 1
        if(frame_index<start_index or frame_index>end_index):
            continue
        if not ret:
            break
        
        if(frame_index%stride!=0):
            continue
        # 保存帧到指定路径
        frame_path = f"{output_folder}/frame_{frame_index}.jpeg"
        cv2.imwrite(frame_path, frame)
        print(frame_index)
    # 释放视频文件
    cap.release()



# name = '4b8d772d9775f9d6eb1cf44aca850ba1'
# name = '148a386f3aea47b10b3fc0322475138a'
# name = 'ba0b540056881d2a53891c60cdda97e7'
# name = 'bf7f01432e13425ca454a210760689a9'

# video_path = rf"/home/data/sr/raw/video/{name}.mp4"
# output_folder = rf"/home/data/sr/raw/frame/{name}"


# name = '14-01-08-0'

# video_path = rf"/home/data/java_test/20250311/video/{name}.mp4"
video_path = "/mnt/nfs_105/ai/lmf/2025-07-03/output/2384061207009681454/DJI_0192_h264.MP4"
output_folder = rf"/home/work/liwenkai/sc_make_data/test"

# 提取视频所有帧并保存成图片
extract_frames(video_path, output_folder)




