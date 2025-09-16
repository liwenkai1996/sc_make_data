export LABEL_STUDIO_LOCAL_FILES_SERVING_ENABLED=true
export LABEL_STUDIO_LOCAL_FILES_DOCUMENT_ROOT=/mnt/nfs_105/dataset/

设置环境变量
# 数据处理步骤
1、利用make_folder.py 从txt提取数据并按固定数量将数据集划分为若干个子数据集。
2、利用predict2xml.py 利用模型对每个子数据集的图片进行预测，并生成xml。
3、利用buildLabelData.py将xml转为label-studio支持的json格式。
4、将数据集放到label-studio设置的环境变量路径下。
5、利用conda activate label激活含有label-studio依赖的环境，并使用label-studio启动。
6、在label-studio界面点击Settings设置下的Cloud Storge，并点击Add Source Storge，选择local files，将数据的路径进行粘贴，形如/mnt/ nfs_105/dataset/yzc/predict/yzc_2，点击最后的一个Treat every bucket object as a source file按钮。
7、点击import按钮将之前的生成的json进行导入，随后需要点击Settings下的label interface,并选择obeject detection，将如下标签进行粘贴。
8、特别注意，需要所有步骤都完成后才会出现有标注的图片。
gap
ground
head
helmet
offground
safebelt
vest
puddle
crane
tower_crane
hook
machine
ship
slogan
fire
smoke
buoy
hole_safety
hole_unsafety
rebar
scar
wire
nowire
car
truck
bus
cow
sheep
cone
gantry
other



# 代码修改
/home/apps/anaconda3/envs/label/lib/python3.8/site-packages/label_studio_sdk/converter/

converter.py  在导出的xml里增加xml
1121行增加rotation = bbox["rotation"] if "rotation" in bbox else 0.0
1137行增加create_child_node(doc, "rotation", str(rotation), object_node)

/home/apps/anaconda3/envs/label/lib/python3.8/site-packages/label_studio/data_export/

api.py  避免下载图片
181行增加download_resources = False   