
data process v1.0.0
Release Date: 2024-08-19

gongdi -> 工地数据集                             img  3455         xml   3394
soda -> soda数据集                               img  14674        xml   14466
dianli -> 电力数据集                             img  3148         xml   3096
visDrone -> 无人机数据集                          img  7482        xml   6512
other -> other数据集                             img  510          xml   489
background -> 背景，器械数据集                      img  445         xml   362
add -> 纯背景数据集                               img 42            xml   0(这个需要制作空xml)
perDrone  -> 无人机拍摄人的数据集                  img 401           xml   401
fireSmoke -> 火焰烟雾数据集                       img 6148         xml 6148
zengceng ->  增城数据集                           img  3744         xml 2696
yzc—>  预制场数据集                                img  505         xml  373    
yzc_vague-> 预制场直播数据                         img  1455        xml  1454
yzc_add_wire-> 预制场配电柜数据                    img  420         xml  420
yzc_add_new-> 预制场新增加数据                    img  7288         xml  2769
yzc_truck_machine-> 预制场卡车器械数据              img  887         xml  887
yzc_wide-> 预制场广角数据                         img  344         xml  344
处理流程：
    1、soda数据集进行brenner处理，主要针对ground和offground类别brenner分数小于1000000w的数据， 此部分数据图片做马赛克处理，标签中删除相关box，图片和标签分别保存在brenner文件夹下。
    2、对所有的数据进行head和helmet小于5像素删除标签处理，标签保存在delete文件夹下，其中处理soda 的标签来源是brenner文件夹，其它数据都来源raw文件夹。
    3、将所有数据集delete文件夹下包含head和safebelt类别的标签提取出来，并将对应图片从raw文件夹提取，其中soda从brenner文件夹提取，图片和标签全部保存在enhance文件夹下。
    4、将soda，gongdi，visDrone，other，background、zengceng、yzc的enhance文件夹下的图片和标签全部全部缩小2倍，放大1.5倍，2倍，如果缩小图中有head类别小于10像素，则放弃这张图的缩小，标签和图片全部保存在enhance_process文件夹下。
    5、将dianli，perDrone文件夹下的图片和标签只缩小，缩小倍数依次增加，直到缩小的head或者helmet小于15为止，并将位于15到50像素之间的进行提取，并保证每张图片最多只有5张缩小照片。
    6、fireSmoke、yzc_vague、add、yzc_wide、yzc_truck_machine、yzc_add_wire直接保留raw的文件夹。
    7、根据每类数据文件夹图片和标签的对应关系，分别将其存储到各个数据文件夹下的datasets和labels文件夹，其中labels文件夹里是将xml转换为txt格式进行存储。
    8、对所有数据进行切图程序操作，其中切图尺寸为1088，dianli，perDrone这两个数据集不切图，yzc_add_wire只保留有配电柜类别的数据，add数据集只保留图片，xml为空，其余数据集全部正常切图
    9、将每个文件夹的datasets和labels的数据进行提取，并将训练集和测试验证集的比例设置为90%:5%:5%，分别存储数据到sc_datasets文件夹的train、val，test文件夹。

分包数据需要的处理命令
7z x brenner.zip
cat raw.zip.001 raw.zip.002 raw.zip.003 raw.zip.004 > raw.zip



data process v1.1.0
Release Date: 2024-11-20

gongdi -> 工地数据集                      img  3415      xml   3415
soda -> soda数据集                        img  14466     xml   14466
dianli -> 电力数据集                      img  3096      xml   3096
visDrone -> 无人机数据集                  img  6513      xml   6513
other -> other数据集                     img  490        xml   490
perDrone  -> 无人机拍摄人的数据集         img 401         xml   346
fireSmoke -> 火焰烟雾数据集               img 7968        xml 7968
zengceng ->  增城数据集                   img  2902       xml 2902
cow—>  牛数据集                           img 2097        xml   2904 
sheep—> 羊数据集                          img 8294        xml  8257
ltgs—> 醴潭高速数据集                      img 1000       xml  995
highway —> 公路数据集                     img 119         xml  119
yzc_sr —>  预制场直播超分数据集            img 1455        xml 1454
yzc_video —> 预制场录像数据集              img 4002        xml 3996
yzc_vague  —> 预制场直播数据集             img 1704        xml  1637
yzc_images—>  预制场图片数据集             img  3575       xml  3574  

处理流程：
    1、soda数据集进行brenner处理，主要针对ground和offground类别brenner分数小于1000000w的数据， 此部分数据图片做马赛克处理，标签中删除相关box，图片和标签分别保存在brenner文件夹下。
    2、对所有的数据进行head和helmet小于10像素删除标签处理，标签保存在delete文件夹下，其中处理soda 的标签来源是brenner文件夹，其它数据都来源raw文件夹。
    3、根据每类数据文件夹图片和标签的对应关系，分别将其存储到各个数据文件夹下的datasets和labels文件夹，其中labels文件夹里是将xml转换为txt格式进行存储。
    4、将每个文件夹的datasets和labels的数据进行提取，并将训练集和测试验证集的比例设置为95%:2.5%:2.5%，分别存储数据到sc_datasets文件夹的train、val，test文件夹。



data process v1.2.0
Release Date: 2024-12-24
model v3.1

visDrone_new -> 无人机数据集                  img 5128   xml  5128
gongdi -> 工地数据集                          img 1935   xml  1935
yzc_images_add -> 预制场新增数据集             img 757    xml  754
处理流程：
1、新增visDrone_new数据集，将原visDrone图片中夜晚场景的图片全部删除
2、将异常数据的图片和标签全部挪到move文件夹，包含人的宽高比异常，人的宽异常
3、工地数据剔除部分拍摄不符合场景的数据，并暂时挪走只有吊臂的数据
4、新增yzc_images_add数据集，并去掉other数据集，soda用原始数据集
5、yzc_images，yzc_images_add，zengceng，gongdi，ltgs，yzc_video，dianli，personDrone忽略8以下的标签，其余数据集则忽略4以下的标签
6、yzc_images，yzc_images_add，zengceng，gongdi，ltgs几个数据集缩小至1920分辨率，并增加jpeg损失，此外新增对头和头盔的缩小，分别缩小至15-20，20-30两个区间，如果处理的图片中有目标尺寸小于4，则删除该图片，并保存在process_enhance文件夹
7、训练参数translate=0，scale=1-1.5，degress=0.1，去掉mosaic，reg_max=30，并将offground映射成ground



data process v1.3.0
Release Date: 2025-03-06
model v3.2

xn_video -> 欣诺录像数据   img 1257   xml  1257
xn_vague -> 欣诺直播数据   img 1481   xml  1481
处理流程：
1、其他数据集都与v1.2.0一致，在此基础上，去掉soda数据集,并增加xn_video,xn_vague数据集，此外在visDrone增加bike和electric_bike类别。
2、新增加类别straight_sign 直行路标、left_sign 左转路标、right_sign 右转路标、straight_left_sign 直行左转路标、straight_right_sign 直行右转路标、turn_sign 掉头路标、straight_turn_sign 直行掉头路标、traffic_light 交通灯、bike 自行车、electric_bike  电动自行车、crosswalk 斑马线、camera 摄像头。
3、xn_video忽略8以下的标签，xn_vague忽略4以下的标签,xn_video缩小至1920分辨率，并增加jpeg损失，其余处理和数据集与v1.2.0一致。
4、训练参数translate=0，scale=1-1.5，degress=0.1，去掉mosaic，reg_max=30。

data process v1.4.0
Release Date: 2025-03-26
model v3.3
处理流程：
1.所有数据处理流程都与v1.3.0相同，但是训练的模型是s尺寸模型，之前都是m尺寸

分包数据需要的处理命令
zip -r images_raw.zip images_raw
split -b $((4 * 1024 * 1024 * 1024)) images_raw.zip images_raw_part_
cat images_raw_part_* > images_raw.zip
unzip images_raw.zip




安全带和头需要做数据增强
根据图片尺寸做放大缩小，1920不做缩小