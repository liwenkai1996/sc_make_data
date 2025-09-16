from PIL import Image
from PIL.ExifTags import TAGS

def get_exif(filename):
    image = Image.open(filename)
    exif_data = image._getexif()
    exif = {}
    if exif_data:
        for tag, value in exif_data.items():
            decoded = TAGS.get(tag, tag)
            exif[decoded] = value
    return exif

def get_image_size(filename):
    with Image.open(filename) as img:
        return img.size  # 返回的是一个元组，(宽度, 高度)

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
path = r"/mnt/nfs_105/dataset_new/visDrone/images_raw/0000339_02745_d_0000175.jpg"
print(get_img_info(path))
print(get_exif(path))