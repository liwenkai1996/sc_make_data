from ultralytics import YOLO
import onnx
# from onnxconverter_common import float16
# import onnxmltools
# from onnxmltools.utils.float16_converter import convert_float_to_float16
import os


# root_path = r'/home/model/od/yolov8/v2.2/1920_mosaic/'
# root_path = r'/home/model/od/yolov8/v3/v3.1/1920_rfb_multiseam/'
# root_path = r'/home/model/od/yolov8/v3/v3.2/1920_rfb_multiseam_sec/'
root_path = r'/home/model/od/yx/v10/'
model = YOLO(os.path.join(root_path, 'best.pt'))

model.export(
    format='onnx',
    # format='engine',
    # device=0,
    # batch=13,
    # imgsz=(1920,1920),
    imgsz=(1088,1920),
    dynamic=True,
    simplify=True,
    # half=True,  # gpu only
    # int8=True,
    # nms=True
)

# model = onnxmltools.utils.load_model(os.path.join(root_path, 'best.onnx'))
# model_fp16 = convert_float_to_float16(model)
# onnxmltools.utils.save_model(model_fp16, os.path.join(root_path, 'best_fp16.onnx'))


# 20230630注释掉，为测试netron模型输入输出
# model.export(
#     format='onnx',
#     # format='engine',
#     # device=0,
#     # imgsz=640,
#     dynamic=True,
#     simplify=True,
#     half=False,  # gpu only
#     int8=False,
# )
