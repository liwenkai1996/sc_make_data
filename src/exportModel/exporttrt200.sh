export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin/
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/v6/best_200.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x2560x2560 \
    --optShapes=images:1x3x2560x2560 \
    --maxShapes=images:1x3x2560x2560 \
    --saveEngine=/home/model/v6/best_180_2560_dynamic_simplify_fp16_1_1_1.trt

# mosaic for 200
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/yolov8/v1/1920_mosaic/best.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x1920x1920 \
    --optShapes=images:3x3x1920x1920 \
    --maxShapes=images:3x3x1920x1920 \
    --saveEngine=/home/model/od/yolov8/v1/1920_mosaic/best_mosaic_1920x1920_dynamic_simplify_fp16_1_3_3.trt

# cow for 200
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/hnmsk/v1/best.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x1920x1920 \
    --optShapes=images:3x3x1920x1920 \
    --maxShapes=images:3x3x1920x1920 \
    --saveEngine=/home/model/od/yolov8/v2.1/1920_mosaic_tune/best_mosaic_tune_1920x1920_dynamic_simplify_fp16_1_3_3.trt



# 2560mosaic for 200 
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/yolov8/v2.2/2560_mosaic/best_200.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x2560x2560 \
    --optShapes=images:1x3x2560x2560 \
    --maxShapes=images:1x3x2560x2560 \
    --saveEngine=/home/model/od/yolov8/v2.2/2560_mosaic/best_mosaic_2560x2560_dynamic_simplify_fp16_1_1_1.trt



export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/yolov8/gold/best-sppelan-spd-multiseam-gold-nwd.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x1088x1920 \
    --optShapes=images:1x3x1088x1920 \
    --maxShapes=images:1x3x1088x1920 \
    --saveEngine=/home/model/od/yolov8/gold/best-sppelan-spd-multiseam-gold-nwd_1088x1920_dynamic_simplify_fp16_1_1_1.trt


export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/yolov8/v3/v3.2/1920_rfb_multiseam_sec/best.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x1088x1920 \
    --optShapes=images:1x3x1088x1920 \
    --maxShapes=images:1x3x1088x1920 \
    --saveEngine=/home/model/od/yolov8/v3/v3.2/1920_rfb_multiseam_sec/best-yolov8-p2-rfb-multiseam_1088x1920_dynamic_simplify_fp16_1_1_1.trt


export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/yolov8/v3/v3.2/1920_rfb_multiseam/best_1920*1920.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x1920x1920 \
    --optShapes=images:1x3x1920x1920 \
    --maxShapes=images:1x3x1920x1920 \
    --saveEngine=/home/model/od/yolov8/v3/v3.2/1920_rfb_multiseam/best-yolov8-p2-rfb-multiseam_1920x1920_dynamic_simplify_fp16_1_1_1.trt




export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/mot/osnet_x1_0_imagenet.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x256x128 \
    --optShapes=images:64x3x256x128 \
    --maxShapes=images:128x3x256x128 \
    --saveEngine=/home/model/mot/osnet_x1_0_imagenet.onnx_min1_o64_max128_256_128.trt







export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/yolov8/v3/v3.1/1920_rfb_multiseam/1088_1920.onnx \
    --fp16 \
    --minShapes=images:1x3x1088x1920 \
    --optShapes=images:1x3x1088x1920 \
    --maxShapes=images:1x3x1088x1920 \
    --saveEngine=/home/model/od/yolov8/v3/v3.1/1920_rfb_multiseam/best-yolov8-p2-rfb-multiseam_1088x1920_dynamic_simplify_fp16_1_1_1_v10.trt


export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/work/liwenkai/mmdeploy/work-dir/mmyolo.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=input:1x3x1088x1920 \
    --optShapes=input:1x3x1088x1920 \
    --maxShapes=input:1x3x1088x1920 \
    --saveEngine=/home/work/liwenkai/mmdeploy/work-dir/mmyolo_1088x1920_dynamic_simplify_fp16_1_1_1.trt


export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/work/liwenkai/mmdeploy/work-dir/mmyolo.onnx \
    --fp16 \
    --workspace=4096 \
    --saveEngine=/home/work/liwenkai/mmdeploy/work-dir/mmyolo_1088x1920_dynamic_simplify_fp16_1_1_1.trt


export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/mot/osnet_x1_0_imagenet.onnx \
    --fp16 \
    --minShapes=images:1x3x256x128 \
    --optShapes=images:512x3x256x128 \
    --maxShapes=images:1024x3x256x128 \
    --saveEngine=/home/model/mot/osnet_x1_0_imagenet.onnx_min1_o512_max1024_256_128_V10.trt




export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/yolov8_obb/v1/v1.3/best.onnx \
    --fp16 \
    --minShapes=images:1x3x1088x1920 \
    --optShapes=images:1x3x1088x1920 \
    --maxShapes=images:1x3x1088x1920 \
    --saveEngine=/home/model/od/yolov8_obb/v1/v1.3/best-yolov8-obb-p2-rfb-multiseam_1088x1920_dynamic_simplify_fp16_1_1_1_v10.trt

export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/yx/v10/best.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x1088x1920 \
    --optShapes=images:1x3x1088x1920 \
    --maxShapes=images:1x3x1088x1920 \
    --saveEngine=/home/model/od/yx/v10/best-yolov8-p2-rfb-multiseam_1088x1920_dynamic_simplify_fp16_1_1_1.trt


export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/yx/v6/best1920.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x1920x1920 \
    --optShapes=images:1x3x1920x1920 \
    --maxShapes=images:1x3x1920x1920 \
    --saveEngine=/home/model/od/yx/v6/best-yolov8-p2-rfb-multiseam_1920x1920_dynamic_simplify_fp16_1_1_1.trt


export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/work/liwenkai/sc_make_data/output/inference_model.sim.onnx \
    --fp16 \
    --workspace=4096 \
    --verbose \
    --saveEngine=/home/model/od/rf-detr/xn/inference_model_sim_1008x1792.trt


export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/work/liwenkai/sc_make_data/output/inference_model.sim.onnx \
    --fp16 \
    --saveEngine=/home/model/od/rf-detr/v1/inference_model_sim_1120x1960.trt