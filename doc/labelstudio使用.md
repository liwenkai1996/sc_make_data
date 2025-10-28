
# 环境配置步骤

export LABEL_STUDIO_LOCAL_FILES_SERVING_ENABLED=true
export LABEL_STUDIO_LOCAL_FILES_DOCUMENT_ROOT=/mnt/nfs_105/dataset/
设置环境变量，随后用label-studio启动服务，之后图片放置的路径都需要跟设置的环境变量相一致

# 数据处理步骤
1、数据标注相关的代码都在labelstudio目录下。
2、利用predict2xml.py 利用模型对每个子数据集的图片进行预测，并生成xml。
3、利用xml2json.py将xml转为label-studio支持的json格式。
4、将数据集放到label-studio设置的环境变量路径下。
5、利用conda activate label激活含有label-studio依赖的环境，并使用label-studio启动。
6、在label-studio界面点击Settings设置下的Cloud Storge，并点击Add Source Storge，选择local files，将数据的路径进行粘贴，形如/mnt/ nfs_105/dataset/yzc/predict/yzc_2，点击最后的一个Treat every bucket object as a source file按钮。
7、点击import按钮将之前的生成的json进行导入，随后需要点击Settings下的label interface,并选择obeject detection，将如下标签进行粘贴。
8、特别注意，需要所有步骤都完成后才会出现有标注的图片。
  0: gap
  1: ground
  2: head
  3: helmet
  4: offground
  5: safebelt
  6: vest
  7: puddle
  8: crane
  9: tower_crane
  10: hook
  11: machine
  12: ship
  13: slogan
  14: fire
  15: smoke
  16: buoy
  17: hole_safety
  18: hole_unsafety
  19: rebar
  20: scar
  21: wire
  22: nowire
  23: car
  24: truck
  25: bus
  26: cow
  27: sheep
  28: cone
  29: gantry
  30: other
  31: straight_sign
  32: left_sign
  33: right_sign
  34: straight_left_sign
  35: straight_right_sign
  36: turn_sign
  37: straight_turn_sign
  38: traffic_light
  39: bike
  40: electric_bike
  41: crosswalk
  42: camera
  43: platform_truck
  44: box_truck
  45: fence_truck
  46: tank_truck
  47: mixer_truck
  48: dump_truck
  49: pump_truck
  50: pump_boom
  51: pickup_truck
  52: trailer
  53: tractor
  54: crane_boom
  55: grader
  56: excavator
  57: excavator_boom
  58: bulldozer
  59: forklift
  60: loader
  61: pile
  62: pile_boom
  63: aerial_work
  64: generator
  65: asphalt_paver
  66: drilling_rig
  67: oxygen_cylinder
  68: enclosure
  69: slope
  70: mixing_plant
  71: foundation_pit


# 代码修改
/home/apps/anaconda3/envs/label/lib/python3.8/site-packages/label_studio_sdk/converter/

converter.py  在导出的xml里增加xml
1121行增加rotation = bbox["rotation"] if "rotation" in bbox else 0.0
1137行增加create_child_node(doc, "rotation", str(rotation), object_node)

/home/apps/anaconda3/envs/label/lib/python3.8/site-packages/label_studio/data_export/

api.py  避免下载图片
181行增加download_resources = False   