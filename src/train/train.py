from ultralytics import YOLO


if __name__ == '__main__':
    # model = YOLO(model='./src/smalltrain/yolov8mP2SpdCaH/train/weights/last.pt', task='detect')
    # model = YOLO(model='./src/train/yolov8m-p2-spd-ca-h.yaml', task='detect')
    # model = YOLO(model='./src/train/yolov8m-p2-rfb.yaml', task='detect')
    # model = YOLO(model='./src/train/yolov8m-p2-sppelan.yaml', task='detect')
    # model = YOLO(model='./src/train/yolov8m-p2-spd-sppelan.yaml', task='detect')
    # model = YOLO(model='./src/train/yolov8m-p2-spd-rfb.yaml', task='detect')
    # model = YOLO(model='./src/train/yolov8m-gold-rfb.yaml', task='detect')
    # model = YOLO(model='./src/train/yolov8m-gold-sppelan.yaml', task='detect')
    # model = YOLO(model='./src/train/yolov8m-gold.yaml', task='detect')
    model = YOLO(model='./src/train/yolov8n-p2-rfb-multiseam.yaml', task='detect')
    # model = YOLO(model='./src/train/yolov8m-p2-rfb-multiseam-multiseam.yaml', task='detect')
    # model = YOLO(model='./src/train/yolov8m-p2-rfb-multiseam-h.yaml', task='detect')
    # model = YOLO(model='./src/train/yolov8m-p2-rfb-C2PSA.yaml', task='detect')
    # model = YOLO(model='./src/train/yolov8m-p2-rfb-multiseam_wt.yaml', task='detect')
    # model = YOLO(model='./src/train/yolov8m-gold-rfb-multiseam.yaml', task='detect')
    
    
    # model = YOLO(model='yolov8n.pt', task='detect')
    # model = YOLO(model='./src/train/soda_100_wide/train/weights/last.pt', task='detect')
    # model = YOLO(model='./src/smalltrain/yolov8m-p2-spd-ca-h-csppc.yaml', task='detect')
    # print('YOLO init done ✅')

    model.train(
        data='./src/train/sc.yaml',
        cfg='./src/train/default.yaml',
        epochs=200,
        batch=48,
        imgsz=960,
        # cache='disk',
        device=[0,1,2,3],
        # device=0,
        # workers=8,
        project='./src/train/soda_100_wide/',
        # name='v',
        optimizer='auto',   #学习率0.001，0.01，0.0001
        verbose=True,
        # amp=False,
        resume=True,
        close_mosaic=10,      #禁用马赛克增强
    )


    # from ultralytics import YOLO

    # # Load a model
    # model = YOLO("/home/work/liwenkai/sc_make_data/src/train/soda_train_test/train_yolov8m-rfb-multiseam/train/weights/best.pt")  # load a custom model

    # # Validate the model
    # metrics = model.val(data='/home/work/liwenkai/sc_make_data/src/train/sc.yaml',imgsz=(1920,1920))  # no arguments needed, dataset and settings remembered
    # metrics.box.map  # map50-95
    # metrics.box.map50  # map50
    # metrics.box.map75  # map75
    # metrics.box.maps  # a list contains map50-95 of each category
    # print(metrics.box.map)
    # print(metrics.box.map50)
    # print(metrics.box.map75 )
    # print(metrics.box.maps)
    # nohup python ./src/train/train.py >./log&disown  sudo pkill -f "python.*train.py"
