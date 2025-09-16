from ultralytics import YOLO


if __name__ == '__main__':
    # model = YOLO(r'./src/train/yolov8n-p2-rfb-multiseam-obb.yaml')
    model = YOLO(r'./src/train/obb_train_revise/train/weights/last.pt')
    model.train(
        data='./src/train/sc_obb.yaml',
        cfg='./src/train/default.yaml',
        epochs=200,
        batch=8,
        imgsz=1920,
        # cache='disk',
        device=[0,1,2,3],
        # device=0,
        # workers=8,
        project='./src/train/obb_train_revise/',
        # name='v',
        optimizer='auto',   #学习率0.001，0.01，0.0001
        verbose=True,
        # amp=False,
        resume=True,
        close_mosaic=10,      #禁用马赛克增强
    )


    # from ultralytics import YOLO

    # # Load a model
    # model = YOLO("./src/train/obb_train/train2/weights/last.pt")  # load a custom model

    # # Validate the model
    # metrics = model.val(data='./src/train/sc_obb.yaml',imgsz=(1920,1920),batch=1)  # no arguments needed, dataset and settings remembered
    # metrics.box.map  # map50-95
    # metrics.box.map50  # map50
    # metrics.box.map75  # map75
    # metrics.box.maps  # a list contains map50-95 of each category
    # print(metrics.box.map)
    # print(metrics.box.map50)
    # print(metrics.box.map75 )
    # print(metrics.box.maps)
    # # nohup python ./src/train/train.py >./log&disown  sudo pkill -f "python.*train.py"
