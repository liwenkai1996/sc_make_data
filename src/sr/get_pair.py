import cv2
import os
from skimage.metrics import structural_similarity as ssim

# 获取同步帧号
def get_syn_frame(v_path):
    cap = cv2.VideoCapture(v_path)
    if not cap.isOpened():
        print("无法打开视频文件")
        return
    
    # 初始化前一帧的分辨率
    ret, frame = cap.read()
    if not ret:
        print("无法读取视频帧")
        return
    
    prev_height, prev_width = frame.shape[:2]

    # 帧编号
    frame_number = 1

    while True:
        # 读取下一帧
        ret, frame = cap.read()
        if not ret:
            break
        
        # 获取当前帧的分辨率
        height, width = frame.shape[:2]
        
        # 检查与前一帧的分辨率是否不同
        if height != prev_height or width != prev_width:
            print(f"分辨率在帧 {frame_number} 发生变化: 从 {prev_width}x{prev_height} 到 {width}x{height}")
            cap.release()
            return frame_number + 1
        
        # 更新前一帧的分辨率和帧编号
        prev_height, prev_width = height, width
        frame_number += 1

    cap.release()


def compare_frames(frame1, frame2):
    # 转换为灰度图像
    gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)
    
    # 计算两帧之间的 SSIM
    s = ssim(gray1, gray2)
    return s

def mk_dir(path):
    if not os.path.exists(path):
        os.makedirs(path)    

if __name__ == "__main__":
    file_name = '2024_0916_1100'  # low 2865    hight 93  threshold  0.7
    file_name = '2024_0915_1100'  # low 2310    hight 43  threshold  0.7
    file_name = '2024_0919_1700'  # low 3543    hight 33  threshold  0.95
    file_name = '2024_0919_1100'  # low 2800    hight 27  threshold  0.8
    file_name = '2024_0924_1100'  # low 2330    hight 34  threshold  0.8
    file_name = '2024_0923_1700'  # low 3600    hight 52  threshold  0.9
    threshold = 0.9
    lr_start_frame = 3600
    gt_start_frame = 52   
    gt_path = rf'/home/user/liling/data/sr_data/pair_data/gt/{file_name}_high.mp4'  
    lr_path = rf'/home/user/liling/data/sr_data/pair_data/lr/{file_name}_low.mp4'   
    root_path = rf'/dev/shm/sr_data/{file_name}'
    mk_dir(root_path)
    gt_out = rf'{root_path}/gt'
    lr_out = rf'{root_path}/lr'
    mk_dir(gt_out)
    mk_dir(lr_out)
    lr_start_frame = 2865
    gt_start_frame = 0
    threshold = 0.7
    # 分辨率变化同步
    # start_frame = get_syn_frame(lr_path)
    # print(start_frame)
    
     
    cap_gt = cv2.VideoCapture(gt_path)
    cap_lr = cv2.VideoCapture(lr_path)
    # 设置起始帧
    cap_lr.set(cv2.CAP_PROP_POS_FRAMES, lr_start_frame)
    cap_gt.set(cv2.CAP_PROP_POS_FRAMES, gt_start_frame)

    # sim同步
    _, lr_frame = cap_lr.read()
    ratio = 2
    while True:
        ret, gt_frame = cap_gt.read()
        if not ret:
            gt_start_frame = -1
            break
        
        resize_height,resize_with = lr_frame.shape[0]*ratio,lr_frame.shape[1]*ratio
        gt_frame_cropped = gt_frame[0:resize_height, 0:resize_with,:]
        similarity = compare_frames(gt_frame_cropped, cv2.resize(lr_frame, dsize=(None, None), fx=ratio, fy=ratio))
        print(similarity,gt_start_frame)
        gt_start_frame+=1
        if similarity > threshold:
            start_frame = 0
            cv2.imwrite(os.path.join(gt_out, f'{file_name}_{start_frame}.png'), gt_frame_cropped)
            cv2.imwrite(os.path.join(lr_out, f'{file_name}_{start_frame}.png'), lr_frame)
            break
    if(gt_start_frame==-1):
        print('没找到匹配视频')
    else:
        start_frame += 1

        while True:
            gt_ret, gt_frame = cap_gt.read()
            resize_height,resize_with = lr_frame.shape[0]*ratio,lr_frame.shape[1]*ratio
            gt_frame_cropped = gt_frame[0:resize_height, 0:resize_with,:]
            ret_lr, frame_lr = cap_lr.read()

            if not gt_ret or not ret_lr:
                break
            print(start_frame)
            # 保存图片
            cv2.imwrite(os.path.join(gt_out, f'{file_name}_{start_frame}.png'), gt_frame_cropped)
            cv2.imwrite(os.path.join(lr_out, f'{file_name}_{start_frame}.png'), frame_lr)

            start_frame += 1

    
    cap_gt.release()
    cap_lr.release()



