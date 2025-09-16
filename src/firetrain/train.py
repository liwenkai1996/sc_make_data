from ultralytics import YOLO


if __name__ == '__main__':
    
    model = YOLO(model='/opt/users/lwk/sc_submit_handle/model/train4/weights/last.pt', task='detect')
    print('YOLO init done ✅')

    model.train(
        data='./src/firetrain/sc.yaml',
        cfg='./src/firetrain/default.yaml',
        epochs=30,
        batch=8,
        imgsz=640,
        # cache='disk',
        device=0,
        # workers=8,
        project='test/fireTestModel',
        # name='v',
        optimizer='auto',
        verbose=True,
        # amp=False,
        # resume=True,
        close_mosaic=0,      #禁用马赛克增强
    )
