import cv2
import os


def clip_video(input_video_path, start_time, end_time, output_video_path):
    """
    使用OpenCV截取视频的指定时间段，并保存为新的视频文件

    :param input_video_path: 输入视频的路径
    :param start_time: 开始时间（秒）
    :param end_time: 结束时间（秒）
    :param output_video_path: 输出视频的路径
    """
    # 打开视频文件
    cap = cv2.VideoCapture(input_video_path)
    if not cap.isOpened():
        print("无法打开视频文件")
        return

    # 获取视频的帧率、宽度和高度
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    # 计算起始帧和结束帧的索引
    start_frame = int(start_time * fps)
    end_frame = int(end_time * fps)

    # 创建VideoWriter对象，用于保存截取后的视频
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))

    frame_index = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_index >= start_frame and frame_index < end_frame:
            out.write(frame)

        frame_index += 1

    # 释放资源
    cap.release()
    out.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    input_video_path = "/home/data/yzc_video/20250103/input/11-31-31.mp4"
    start_time = 76
    end_time = 106
    output_video_path = "/home/data/yzc_video/20250103/input/11-31-31_clipped.mp4"
    # 如果输出目录不存在，则创建它
    output_dir = os.path.dirname(output_video_path)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    clip_video(input_video_path, start_time, end_time, output_video_path)