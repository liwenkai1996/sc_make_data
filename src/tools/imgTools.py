import cv2
import numpy as np
import math
import xml.etree.ElementTree as ET
import os
import sys
from PIL import Image
from PIL.ExifTags import TAGS
sys.path.append('./src')
from config.common import CLASSES
def show_img(img):
    cv2.namedWindow('img', 0)
    cv2.imshow('img', img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def save_img(file_name, img):
    suffix: str = file_name.split('.')[-1].lower()
    if suffix == 'jpg':
        cv2.imwrite(file_name, img, [cv2.IMWRITE_JPEG_QUALITY, 100])
    else:
        cv2.imwrite(file_name, img, [cv2.IMWRITE_PNG_COMPRESSION, 100])


def show_annos(img_path, label_path, type="yolo"):
    image = cv2.imread(img_path) if isinstance(img_path, str) else img_path

    if isinstance(label_path, str):
        with open(label_path, 'r') as file:
            lines = file.readlines()
    elif isinstance(label_path, list):
        lines = label_path
    else:
        raise ("know type of label_path")

    for line in lines:
        data = line.split()  # 分割标签数据
        class_id = int(data[0])  # 类别
        if type == 'yolo':
            x, y, width, height = map(float, data[1:])  # 边界框坐标

            # 计算边界框的左上角和右下角坐标
            left = int((x - width / 2) * image.shape[1])
            top = int((y - height / 2) * image.shape[0])
            right = int((x + width / 2) * image.shape[1])
            bottom = int((y + height / 2) * image.shape[0])
        elif type == 'xxyy':
            xmin, xmax, ymin, ymax = map(float, data[1:])
            left = int(xmin)
            top = int(ymin)
            right = int(xmax)
            bottom = int(ymax)

        # 绘制边界框
        color = (0, 255, 0)  # 绿色
        thickness = 2
        image = cv2.rectangle(image, (left, top),
                              (right, bottom), color, thickness)

        # 在边界框上显示类别
        label = f"C {class_id}"
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.5
        font_thickness = 1
        label_size, _ = cv2.getTextSize(
            label, font, font_scale, font_thickness)
        label_x = right
        label_y = top + int((bottom - top)/2)
        image = cv2.putText(image, label, (label_x, label_y),
                            font, font_scale, color, font_thickness)

    return image


def make_divisible(x, divisor):
    # Returns nearest x divisible by divisor
    # if isinstance(divisor, torch.Tensor):
    #     divisor = int(divisor.max())  # to int
    return math.ceil(x / divisor) * divisor


def check_img_size(imgsz, s=32, floor=0):
    # Verify image size is a multiple of stride s in each dimension
    if isinstance(imgsz, int):  # integer i.e. img_size=640
        new_size = max(make_divisible(imgsz, int(s)), floor)
    else:  # list i.e. img_size=[640, 480]
        imgsz = list(imgsz)  # convert to list if tuple
        new_size = [max(make_divisible(x, int(s)), floor) for x in imgsz]
    if new_size != imgsz:
        print(
            f'WARNING  --img-size {imgsz} must be multiple of max stride {s}, updating to {new_size}')
    return new_size


def letterbox(im, new_shape=(640, 640), color=(114, 114, 114), auto=True, scaleFill=False, scaleup=True, stride=32,is_letter=False):
    # Resize and pad image while meeting stride-multiple constraints
    #暂时写死
    # new_shape=(1088,1920)
    
    shape = im.shape[:2]  # current shape [height, width]
    if isinstance(new_shape, int):
        new_shape = (new_shape, new_shape)

    # Scale ratio (new / old)
    r = min(new_shape[0] / shape[0], new_shape[1] / shape[1])
    if not scaleup:  # only scale down, do not scale up (for better val mAP)
        r = min(r, 1.0)

    # Compute padding
    ratio = r, r  # width, height ratios
    new_unpad = int(round(shape[1] * r)), int(round(shape[0] * r))
    dw, dh = new_shape[1] - new_unpad[0], new_shape[0] - \
        new_unpad[1]  # wh padding
    if auto:  # minimum rectangle
        dw, dh = np.mod(dw, stride), np.mod(dh, stride)  # wh padding
    elif scaleFill:  # stretch
        dw, dh = 0.0, 0.0
        new_unpad = (new_shape[1], new_shape[0])
        ratio = new_shape[1] / shape[1], new_shape[0] / \
            shape[0]  # width, height ratios


    if shape[::-1] != new_unpad:  # resize
        if max(ratio) < 1:
            im = cv2.resize(im, new_unpad, interpolation=cv2.INTER_AREA)
        else:
            im = cv2.resize(im, new_unpad, interpolation=cv2.INTER_LINEAR)
    if(is_letter):
        dw /= 2  # divide padding into 2 sides
        dh /= 2
        top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
        left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    else:
        top, bottom = 0, int(round(dh + 0.1))
        left, right = 0, int(round(dw + 0.1))
    im = cv2.copyMakeBorder(im, top, bottom, left, right,
                            cv2.BORDER_CONSTANT, value=color)  # add border
    return im, ratio, (dw, dh)


def padding(img, new_shape, color=(114, 114, 114), center=False):
    shape = img.shape[:2]  # raw shape hw
    if isinstance(new_shape, int):
        new_shape = (new_shape, new_shape)
    h_pad, w_pad = new_shape[0]-shape[0], new_shape[1]-shape[1]

    if center:
        h_pad /= 2
        w_pad /= 2
        top, bottom = int(round(h_pad - 0.1)), int(round(h_pad + 0.1))
        left, right = int(round(w_pad - 0.1)), int(round(w_pad + 0.1))
    else:
        top, bottom = 0, int(round(h_pad + 0.1))
        left, right = 0, int(round(w_pad + 0.1))
    img = cv2.copyMakeBorder(img, top, bottom, left, right,
                             cv2.BORDER_CONSTANT, value=color)  # add border
    return img, h_pad, w_pad


def get_fields(obj):
    """获取需要合并的字段列表"""
    return [attr for attr in dir(obj) 
            if not attr.startswith('_') and isinstance(getattr(obj, attr), list)]

def xyxy2xywh(x):
    # Convert nx4 boxes from [x1, y1, x2, y2] to [x, y, w, h] where xy1=top-left, xy2=bottom-right
    y = np.copy(x)
    # y[..., 0] = (x[..., 0] + x[..., 2]) / 2  # x center
    # y[..., 1] = (x[..., 1] + x[..., 3]) / 2  # y center
    y[..., 2] = x[..., 2] - x[..., 0]  # width
    y[..., 3] = x[..., 3] - x[..., 1]  # height
    return y


def xywh2xyxy(x):
    # Convert nx4 boxes from [x1, y1, x2, y2] to [x, y, w, h] where xy1=top-left, xy2=bottom-right
    y = np.copy(x)
    # y[..., 0] = (x[..., 0] + x[..., 2]) / 2  # x center
    # y[..., 1] = (x[..., 1] + x[..., 3]) / 2  # y center
    y[..., 2] = x[..., 2] + x[..., 0]  # width
    y[..., 3] = x[..., 3] + x[..., 1]  # height
    return y


# def draw_box(image: np.ndarray, result_annos: DetectionResult, line_size: int, font_size: int) -> np.ndarray:
#     for box, label, score in zip(result_annos.boxes, result_annos.label_ids, result_annos.scores):
#         cv2.rectangle(image, (int(box[0]), int(box[1])), (int(box[2]), int(box[3])), C_COLOR[label], line_size)
#         cv2.putText(image, f'{label} {round(score, 2)}', (int(box[0]), int(box[1])), cv2.FONT_HERSHEY_SIMPLEX, font_size, C_COLOR[label], 2)
#     return image

def draw_boxes_from_xml_folder(image_folder, xml_folder, output_folder):
    for img_file in os.listdir(image_folder):
        print(img_file)
        # if(img_file!='74f020a930a439947dee240b791be1d3.jpeg'):
        #     continue
        file_suffix_list = ['.jpg','.png','.jpeg','.PNG','.JPG','.jpeg']
        file_suffix = os.path.splitext(img_file)[1]
        if file_suffix in file_suffix_list:
            xml_file = os.path.join(
                xml_folder, img_file.replace(file_suffix, '.xml'))
            if os.path.exists(xml_file):
                output_img_file = os.path.join(output_folder, img_file)
                draw_boxes_from_xml(xml_file, os.path.join(
                    image_folder, img_file), output_img_file)


def draw_boxes_from_xml(xml_file, img_file, output_img_file):
    # 读取XML文件
    tree = ET.parse(xml_file)
    root = tree.getroot()

    # 读取图像文件
    img = cv2.imread(img_file)
    category_list = []
    for obj in root.findall('object'):
        category = obj.find('name').text
        category_list.append(category)
    # if('crane' not in category_list):
    #     return 
    # 遍历XML文件中的每个对象
    for obj in root.findall('object'):
        # 读取边界框坐标
        xmin = int(float(obj.find('bndbox/xmin').text))
        ymin = int(float(obj.find('bndbox/ymin').text))
        xmax = int(float(obj.find('bndbox/xmax').text))
        ymax = int(float(obj.find('bndbox/ymax').text))
        category = obj.find('name').text
        # if(category!='crane'):
        #     continue
        # 获取旋转角度（弧度制）
        rotation_deg = float(obj.find('rotation').text)
        # 将角度制转换为弧度制
        rotation_rad = np.deg2rad(rotation_deg)
        # 原始四个顶点坐标
        original_points = np.array([
            [xmin, ymin],
            [xmax, ymin],
            [xmax, ymax],
            [xmin, ymax]
        ])

        # 旋转后四个顶点坐标
        rotated_points = []
        for point in original_points:
            # 平移到以左上角为原点
            translated_x = point[0] - xmin
            translated_y = point[1] - ymin

            # 旋转操作
            new_x = translated_x * np.cos(rotation_rad) - translated_y * np.sin(rotation_rad)
            new_y = translated_x * np.sin(rotation_rad) + translated_y * np.cos(rotation_rad)

            # 平移回原来位置
            final_x = new_x + xmin
            final_y = new_y + ymin

            rotated_points.append([final_x, final_y])

        rotated_points = np.array(rotated_points, dtype=np.int32)

        # 在图像上绘制旋转后的边界框
        cv2.polylines(img, [rotated_points], True, (0, 255, 0), 2)

        # 在边界框上显示类别
        label = category
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.8
        font_thickness = 2
        label_size, _ = cv2.getTextSize(
            label, font, font_scale, font_thickness)
        label_x = xmin
        label_y = ymin + int((ymax - ymin)/2)
        img = cv2.putText(img, label, (label_x, label_y),
                          font, font_scale, (255, 0, 0), font_thickness)

    # 保存带有边界框的图像
    cv2.imwrite(output_img_file, img)

def draw_box_from_txt_folder(image_folder, label_folder, save_floder):
    for image_file in os.listdir(image_folder):
        print(image_file)
        file_suffix_list = ['.jpg','png','jpeg','PNG','JPG',"JPEG",'.jpeg']
        file_suffix = os.path.splitext(image_file)[1]
        if file_suffix in file_suffix_list:
            image_path = os.path.join(image_folder, image_file)


            # 读取对应的标签文件
            label_file = os.path.splitext(image_file)[0] + '.txt'
            label_path = os.path.join(label_folder, label_file)

            if os.path.exists(label_path):
                image = cv2.imread(image_path)
                with open(label_path, 'r') as f:
                    labels = f.readlines()

                # 循环遍历每个标签，并绘制在图片上
                for line in labels:
                    class_id, x, y, width, height = line.split(' ')[:5]
                    x, y, width, height = map(float, [x, y, width, height])
                    x1 = int((x - width/2) * image.shape[1])
                    y1 = int((y - height/2) * image.shape[0])
                    x2 = int((x + width/2) * image.shape[1])
                    y2 = int((y + height/2) * image.shape[0])
                    cv2.rectangle(image, (x1, y1), (x2, y2), (0, 0, 255), 2)
                    text_size, _ = cv2.getTextSize(class_id, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
                    text_w, text_h = text_size
                    cv2.rectangle(image, (x1, y1 - text_h - 4), (x1 + text_w, y1), (0,255,0), -1)
                    cv2.putText(image, class_id, (x1, y1 - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)

                # 保存图片
                cv2.imwrite(os.path.join(save_floder, image_file), image)
                
                
def draw_box_from_predict_txt_folder(image_folder, label_folder, save_floder):
    for image_file in os.listdir(image_folder):
        print(image_file)
        file_suffix_list = ['.jpg','png','jpeg','PNG','JPG',"JPEG",'.jpeg']
        file_suffix = os.path.splitext(image_file)[1]
        if file_suffix in file_suffix_list:
            image_path = os.path.join(image_folder, image_file)


            # 读取对应的标签文件
            label_file = os.path.splitext(image_file)[0] + '.txt'
            label_path = os.path.join(label_folder, label_file)

            if os.path.exists(label_path):
                image = cv2.imread(image_path)
                with open(label_path, 'r') as f:
                    labels = f.readlines()

                # 循环遍历每个标签，并绘制在图片上
                for line in labels:
                    class_id= int(float(line.split(' ')[0]))   
                    score = float(line.split(' ')[1])
                    box = [int(float(b)) for b in line.split(' ')[2:6]]
                    class_name = CLASSES[class_id]
                    cv2.rectangle(image, (int(box[0]), int(box[1])), (int(box[2]), int(box[3])), (0, 0, 255), 2)
                    cv2.putText(image, f'{class_name} {round(score, 2)}', (int(box[0]), int(box[1]+20)), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255,0), 2)

                # 保存图片
                cv2.imwrite(os.path.join(save_floder, image_file), image)
                

def draw_box_from_obb_txt_folder(image_folder, label_folder, save_floder):
    for image_file in os.listdir(image_folder):
        print(image_file)
        file_suffix_list = ['.jpg','png','jpeg','PNG','JPG',"JPEG",'.jpeg']
        file_suffix = os.path.splitext(image_file)[1]
        if file_suffix in file_suffix_list:
            image_path = os.path.join(image_folder, image_file)
    
    
    
            image = cv2.imread(image_path)
            height, width = image.shape[:2]
            
            label_file = os.path.splitext(image_file)[0] + '.txt'
            label_path = os.path.join(label_folder, label_file)
            save_path = os.path.join(save_floder, image_file)
            if os.path.exists(label_path):
                with open(label_path, 'r') as f:
                    lines = f.readlines()

                for line in lines:
                    parts = line.strip().split()
                    class_id = int(parts[0])
                    class_name = CLASSES[class_id]
                    points = [float(p) for p in parts[1:]]
                    points = np.array(points).reshape(-1, 2)
                    points[:, 0] *= width
                    points[:, 1] *= height
                    points = points.astype(np.int32)
                    cv2.polylines(image, [points], isClosed=True, color=(0, 255, 0), thickness=2)

                cv2.imwrite(save_path, image)
                
                
def get_exif(filename):
    image = Image.open(filename)
    exif_data = image._getexif()
    exif = {}
    if exif_data:
        for tag, value in exif_data.items():
            decoded = TAGS.get(tag, tag)
            exif[decoded] = value
    return exif


def get_img_info(img_path):
    b = b"\x3c\x2f\x72\x64\x66\x3a\x44\x65\x73\x63\x72\x69\x70\x74\x69\x6f\x6e\x3e"
    a = b"\x3c\x72\x64\x66\x3a\x44\x65\x73\x63\x72\x69\x70\x74\x69\x6f\x6e\x20"

    aa=["\x3c\x72\x64\x66\x3a\x44\x65\x73\x63\x72\x69\x70\x74\x69\x6f\x6e\x20"]
    bb=["\x3c\x2f\x72\x64\x66\x3a\x44\x65\x73\x63\x72\x69\x70\x74\x69\x6f\x6e\x3e"]

    #xml format to save EXIF的数据规范
    # aa ['<rdf:Description ']
    # print("aa",aa)
    # bb ['</rdf:Description>']
    # print("bb",bb)

    img = open(img_path, 'rb')
    # bytearray() 方法返回一个新字节数组
    data = bytearray()
    #标识符,
    flag = False

    for i in img.readlines():
        # 按行读取二进制信息，标签成对出现
        if a in i:
            flag = True
        if flag:
            #把第i行数据复制到新数组中
            data += i
        if b in i:
            break
    # print("data",data)

    if len(data) > 0:
        data = str(data.decode('ascii'))
        # print(data)
        #filter()函数用于过滤序列，过滤掉不符合条件的元素，返回符合条件的元素组成新列表。
        #filter(function,iterable) ,function -- 判断函数。iterable -- 可迭代对象
        #python允许用lambda关键字创造匿名函数。
        # 在 lambda 关键字之后、冒号左边为参数列表，可不带参数，也可有多个参数。若有多个参数，则参数间用逗号隔开，冒号右边为 lambda 表达式的返回值。
        #left--->right
        # judge condition 'drone-dji:' in x
        lines = list(filter(lambda x: 'drone-dji:' in x, data.split("\n")))
        # print("lines",lines)
        dj_data_dict = {}
        for d in lines:
            # remove 'drone-dji:'
            d = d.strip()[10:]
            # k is name
            # v is value
            k, v = d.split("=")
            # print(f"{k} : {v}")
            dj_data_dict[k] = v[1:-1]
        return dj_data_dict
