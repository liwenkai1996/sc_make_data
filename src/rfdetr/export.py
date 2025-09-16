from rfdetr import RFDETRBase

model = RFDETRBase(pretrain_weights=r'/home/model/od/rf-detr/v1/checkpoint_best_ema.pth',
                   resolution=1960,)

model.export(
    simplify=True,
    # shape=(1288, 1680),
    shape=(1120, 1960),
    opset_version=23,
    tensorrt=False,
    dynamic_true = None,
)


