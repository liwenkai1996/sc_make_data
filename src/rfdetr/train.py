from rfdetr import RFDETRBase
from multiprocessing import freeze_support

import os
os.environ['CUDA_LAUNCH_BLOCKING'] = '1'

# proxy_url = 'http://127.0.0.1:7890'
# os.environ['HTTP_PROXY'] = proxy_url
# os.environ['HTTPS_PROXY'] = proxy_url
# os.environ['http_proxy'] = proxy_url
# os.environ['https_proxy'] = proxy_url

# 在训练前设置
# import torch
# os.environ['CUDA_VISIBLE_DEVICES'] = '2'  # 使用第3张卡
# # 或者
# torch.cuda.set_device(2)  # 直接设置设备

if __name__ == '__main__':
    freeze_support()
        
    model = RFDETRBase()

    model.train(
        dataset_dir=r'/workspace/data1/dataset_vit/yzc_zc_test/yzc_zc_vit_test/output/images', 
        epochs=200, 
        batch_size=2, 
        grad_accum_steps=4, 
        lr=1e-4, 
        output_dir=r'/workspace/data1/dataset_vit/yzc_zc_test/yzc_zc_vit_test/model_decay',
        early_stopping=True,
        resolution=1680,#952,448
        tensorboard=True,
        # wandb=True,
        # run='RFDETR_obb',
        resume=r'/workspace/data1/dataset_vit/yzc_zc_test/yzc_zc_vit_test/model/checkpoint.pth'  # Path to the checkpoint file
    )
    #nohup python ./train.py > logger_vit.txt 2>&1&disown
    # ps -ef | grep "train.py"
    #指定节点
    #CUDA_VISIBLE_DEVICES=0,1,2,3  nohup python -m torch.distributed.launch --nproc_per_node=4 --use_env /workspace/liling/code/detr/train.py > logger_vit.txt 2>&1&disown
    #exit
    
    #  CUDA_VISIBLE_DEVICES=0,1 nohup python -m torch.distributed.launch --nproc_per_node=2 --use_env /workspace/liling/code/detr/train.py > logger_yzc_zc_vit2.txt 2>&1&disown