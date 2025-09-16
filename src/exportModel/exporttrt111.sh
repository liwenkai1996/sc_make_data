export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/TensorRT-8.6.1.6/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/TensorRT-8.6.1.6/bin
/home/opt/local/TensorRT-8.6.1.6/bin/trtexec \
    --onnx=/home/model/od/yolov8/v1/1920_mosaic/best.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x1088x1920 \
    --optShapes=images:1x3x1088x1920 \
    --maxShapes=images:1x3x1088x1920 \
    --saveEngine=/home/model/v6/best_180_1088x1920_dynamic_simplify_fp16_1_1_1.trt


# mosaic for 111
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/yolov8/v1/1920_mosaic/best.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x1920x1920 \
    --optShapes=images:3x3x1920x1920 \
    --maxShapes=images:3x3x1920x1920 \
    --saveEngine=/home/model/od/yolov8/v1/1920_mosaic/best_1920x1920_dynamic_simplify_fp16_1_3_3.trt


export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/yolov8/v1/1920_mosaic/best_1920_1088.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x1920x1088 \
    --optShapes=images:1x3x1920x1088 \
    --maxShapes=images:1x3x1920x1088 \
    --saveEngine=/home/model/od/yolov8/v1/1920_mosaic/best_mosaic_1088x1920_dynamic_simplify_fp16_1_1_1_111.trt


# mosaic for 111  1088*1920
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/yolov8/v2.2/1920_mosaic/best.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x1088x1920 \
    --optShapes=images:1x3x1088x1920 \
    --maxShapes=images:1x3x1088x1920 \
    --saveEngine=/home/model/od/yolov8/v2.2/1920_mosaic/best_mosaic_1088x1920_dynamic_simplify_fp16_1_1_1.trt


# 2560mosaic for 111  2560*2560
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/yolov8/v2.2/2560_mosaic/best.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x2560x2560 \
    --optShapes=images:1x3x2560x2560 \
    --maxShapes=images:1x3x2560x2560 \
    --saveEngine=/home/model/od/yolov8/v2.2/2560_mosaic/best_mosaic_2560x2560_dynamic_simplify_fp16_1_1_1.trt    



export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/yolov8/v3/v3.1/1920_rfb_multiseam/best_1088*1920.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x1088x1920 \
    --optShapes=images:1x3x1088x1920 \
    --maxShapes=images:1x3x1088x1920 \
    --saveEngine=/home/model/od/yolov8/v3/v3.1/1920_rfb_multiseam/best-yolov8-p2-rfb-multiseam_1088x1920_dynamic_simplify_fp16_1_1_1.trt


export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/yolov8/v3/v3.1/1920_rfb_multiseam/best_1920*1920.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x1920x1920 \
    --optShapes=images:1x3x1920x1920 \
    --maxShapes=images:1x3x1920x1920 \
    --saveEngine=/home/model/od/yolov8/v3/v3.1/1920_rfb_multiseam/best-yolov8-p2-rfb-multiseam_1920x1920_dynamic_simplify_fp16_1_1_1.trt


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
    --onnx=/home/model/od/yolov8_obb/v1/v1.4/best.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x1088x1920 \
    --optShapes=images:1x3x1088x1920 \
    --maxShapes=images:1x3x1088x1920 \
    --saveEngine=/home/model/od/yolov8_obb/v1/v1.4/best-yolov8-obb-p2-rfb-multiseam_1088x1920_dynamic_simplify_fp16_1_1_1.trt



export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/rf-detr/v1/v1.1/inference_model.onnx \
    --fp16 \
    --workspace=4096 \
    --shapes=input:1x3x952x952 \
    --saveEngine=/home/model/od/rf-detr/v1/v1.1/best-inference_model_952x952_fp16_1_1_1.trt


export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/opt/local/tensorrt/targets/x86_64-linux-gnu/lib/
cd /home/opt/local/tensorrt/bin
/home/opt/local/tensorrt/bin/trtexec \
    --onnx=/home/model/od/rf-detr/v1/v1.1/inference_model.onnx \
    --fp16 \
    --workspace=4096 \
    --saveEngine=/home/model/od/rf-detr/v1/v1.1/best-inference_model_952x952_fp16_1_1_1.trt