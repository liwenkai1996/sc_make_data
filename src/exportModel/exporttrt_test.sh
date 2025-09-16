云服务器
2176x3840
[09/02/2024-15:31:19] [I] Average on 10 runs - GPU latency: 34.2569 ms - Host latency: 49.1983 ms (enqueue 2.33972 ms)
[09/02/2024-15:31:19] [I] Average on 10 runs - GPU latency: 34.2664 ms - Host latency: 49.1994 ms (enqueue 2.33983 ms)
[09/02/2024-15:31:19] [I] Average on 10 runs - GPU latency: 34.2776 ms - Host latency: 49.2221 ms (enqueue 2.35783 ms)
[09/02/2024-15:31:19] [I] Average on 10 runs - GPU latency: 34.2719 ms - Host latency: 49.2087 ms (enqueue 2.27551 ms)
[09/02/2024-15:31:19] [I] Average on 10 runs - GPU latency: 34.2786 ms - Host latency: 49.2108 ms (enqueue 2.27938 ms)
[09/02/2024-15:31:19] [I] Average on 10 runs - GPU latency: 34.2786 ms - Host latency: 49.2191 ms (enqueue 2.4131 ms)
[09/02/2024-15:31:19] [I] Average on 10 runs - GPU latency: 34.2911 ms - Host latency: 49.2285 ms (enqueue 2.35313 ms)
[09/02/2024-15:31:19] [I] Average on 10 runs - GPU latency: 34.2853 ms - Host latency: 49.2267 ms (enqueue 2.37554 ms)
[09/02/2024-15:31:19] [I] Average on 10 runs - GPU latency: 34.2782 ms - Host latency: 49.2096 ms (enqueue 2.37114 ms)
export LD_LIBRARY_PATH=/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH
export LD_LIBRARY_PATH=/data/tensortrt/TensorRT-8.6.1.6/lib:$LD_LIBRARY_PATH
cd /data/tensortrt/TensorRT-8.6.1.6/bin/
/data/tensortrt/TensorRT-8.6.1.6/bin/trtexec \
    --onnx=/data/model/best_197_2176_3840.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x2176x3840 \
    --optShapes=images:1x3x2176x3840 \
    --maxShapes=images:1x3x2176x3840 \
    --saveEngine=/data/model/best_197_2176_3840_dynamic_simplify_fp16_1_1_1.trt


1440x2560
[09/02/2024-16:12:47] [I] Average on 10 runs - GPU latency: 14.6528 ms - Host latency: 21.2506 ms (enqueue 2.30837 ms)
[09/02/2024-16:12:47] [I] Average on 10 runs - GPU latency: 14.6615 ms - Host latency: 21.2689 ms (enqueue 2.31707 ms)
[09/02/2024-16:12:47] [I] Average on 10 runs - GPU latency: 14.6609 ms - Host latency: 21.2574 ms (enqueue 2.46171 ms)
[09/02/2024-16:12:47] [I] Average on 10 runs - GPU latency: 14.6682 ms - Host latency: 21.2659 ms (enqueue 2.42813 ms)
[09/02/2024-16:12:47] [I] Average on 10 runs - GPU latency: 14.6678 ms - Host latency: 21.2668 ms (enqueue 2.5056 ms)
[09/02/2024-16:12:47] [I] Average on 10 runs - GPU latency: 14.671 ms - Host latency: 21.2752 ms (enqueue 3.09624 ms)
[09/02/2024-16:12:47] [I] Average on 10 runs - GPU latency: 14.6689 ms - Host latency: 21.2649 ms (enqueue 2.30646 ms)
[09/02/2024-16:12:47] [I] Average on 10 runs - GPU latency: 14.6676 ms - Host latency: 21.2627 ms (enqueue 2.74528 ms)
[09/02/2024-16:12:47] [I] Average on 10 runs - GPU latency: 14.6633 ms - Host latency: 21.2683 ms (enqueue 3.67561 ms)
[09/02/2024-16:12:47] [I] Average on 10 runs - GPU latency: 14.6659 ms - Host latency: 21.2936 ms (enqueue 3.02081 ms)
export LD_LIBRARY_PATH=/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH
export LD_LIBRARY_PATH=/data/tensortrt/TensorRT-8.6.1.6/lib:$LD_LIBRARY_PATH
cd /data/tensortrt/TensorRT-8.6.1.6/bin/
/data/tensortrt/TensorRT-8.6.1.6/bin/trtexec \
    --onnx=/data/model/best_197_1440_2560.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x1440x2560 \
    --optShapes=images:1x3x1440x2560 \
    --maxShapes=images:1x3x1440x2560 \
    --saveEngine=/data/model/best_197_1440_2560_dynamic_simplify_fp16_1_1_1.trt

1088x1920
[09/02/2024-16:24:14] [I] Average on 10 runs - GPU latency: 7.57054 ms - Host latency: 11.3545 ms (enqueue 2.20927 ms)
[09/02/2024-16:24:14] [I] Average on 10 runs - GPU latency: 7.58651 ms - Host latency: 11.3698 ms (enqueue 2.19873 ms)
[09/02/2024-16:24:14] [I] Average on 10 runs - GPU latency: 7.58968 ms - Host latency: 11.3743 ms (enqueue 2.20462 ms)
[09/02/2024-16:24:14] [I] Average on 10 runs - GPU latency: 7.59604 ms - Host latency: 11.3817 ms (enqueue 2.19725 ms)
[09/02/2024-16:24:14] [I] Average on 10 runs - GPU latency: 7.59071 ms - Host latency: 11.3731 ms (enqueue 2.20201 ms)
[09/02/2024-16:24:14] [I] Average on 10 runs - GPU latency: 7.5905 ms - Host latency: 11.3749 ms (enqueue 2.19504 ms)
[09/02/2024-16:24:14] [I] Average on 10 runs - GPU latency: 7.58937 ms - Host latency: 11.3839 ms (enqueue 2.28707 ms)
[09/02/2024-16:24:14] [I] Average on 10 runs - GPU latency: 7.59501 ms - Host latency: 11.3823 ms (enqueue 2.28746 ms)
export LD_LIBRARY_PATH=/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH
export LD_LIBRARY_PATH=/data/tensortrt/TensorRT-8.6.1.6/lib:$LD_LIBRARY_PATH
cd /data/tensortrt/TensorRT-8.6.1.6/bin/
/data/tensortrt/TensorRT-8.6.1.6/bin/trtexec \
    --onnx=/data/model/best_197_1088_1920.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=images:1x3x1088x1920 \
    --optShapes=images:1x3x1088x1920 \
    --maxShapes=images:1x3x1088x1920 \
    --saveEngine=/data/model/best_197_1088_1920_dynamic_simplify_fp16_1_1_1.trt


sr 1088x1920 48 16 1.3
[09/02/2024-15:58:12] [I] Average on 10 runs - GPU latency: 18.8287 ms - Host latency: 24.3653 ms (enqueue 0.367459 ms)
[09/02/2024-15:58:12] [I] Average on 10 runs - GPU latency: 18.8449 ms - Host latency: 24.3754 ms (enqueue 0.358563 ms)
[09/02/2024-15:58:12] [I] Average on 10 runs - GPU latency: 18.8753 ms - Host latency: 24.4084 ms (enqueue 0.373499 ms)
[09/02/2024-15:58:12] [I] Average on 10 runs - GPU latency: 19.149 ms - Host latency: 24.6846 ms (enqueue 0.356567 ms)
[09/02/2024-15:58:12] [I] Average on 10 runs - GPU latency: 19.3469 ms - Host latency: 24.8799 ms (enqueue 0.361627 ms)
[09/02/2024-15:58:12] [I] Average on 10 runs - GPU latency: 19.2358 ms - Host latency: 24.7708 ms (enqueue 0.351624 ms)
[09/02/2024-15:58:12] [I] Average on 10 runs - GPU latency: 18.9704 ms - Host latency: 24.5066 ms (enqueue 0.342688 ms)
[09/02/2024-15:58:12] [I] Average on 10 runs - GPU latency: 18.9026 ms - Host latency: 24.4337 ms (enqueue 0.337231 ms)
[09/02/2024-15:58:12] [I] Average on 10 runs - GPU latency: 19.0754 ms - Host latency: 24.6064 ms (enqueue 0.336792 ms)
[09/02/2024-15:58:12] [I] Average on 10 runs - GPU latency: 19.2778 ms - Host latency: 24.8282 ms (enqueue 0.377063 ms)
[09/02/2024-15:58:12] [I] Average on 10 runs - GPU latency: 19.2357 ms - Host latency: 24.7748 ms (enqueue 0.357251 ms)
[09/02/2024-15:58:12] [I] Average on 10 runs - GPU latency: 19.0182 ms - Host latency: 24.5712 ms (enqueue 0.361621 ms)
[09/02/2024-15:58:12] [I] Average on 10 runs - GPU latency: 18.9517 ms - Host latency: 24.4875 ms (enqueue 0.348047 ms)
[09/02/2024-15:58:12] [I] Average on 10 runs - GPU latency: 19.0089 ms - Host latency: 24.5464 ms (enqueue 0.347339 ms)
[09/02/2024-15:58:12] [I] Average on 10 runs - GPU latency: 19.2255 ms - Host latency: 24.7622 ms (enqueue 0.346606 ms)
export LD_LIBRARY_PATH=/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH
export LD_LIBRARY_PATH=/data/tensortrt/TensorRT-8.6.1.6/lib:$LD_LIBRARY_PATH
cd /data/tensortrt/TensorRT-8.6.1.6/bin/
/data/tensortrt/TensorRT-8.6.1.6/bin/trtexec \
    --onnx=/data/model/net_g_latest_48_16_1920_1080.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=input:1x3x1080x1920 \
    --optShapes=input:1x3x1080x1920 \
    --maxShapes=input:1x3x1080x1920 \
    --saveEngine=/data/model/net_g_latest_48_16_1920_1080_1_1_1.trt

sr 1080x1920 64 32 2
[09/02/2024-15:54:22] [I] Average on 10 runs - GPU latency: 44.7618 ms - Host latency: 54.5522 ms (enqueue 0.64189 ms)
[09/02/2024-15:54:22] [I] Average on 10 runs - GPU latency: 45.2053 ms - Host latency: 55.0002 ms (enqueue 0.664581 ms)
[09/02/2024-15:54:22] [I] Average on 10 runs - GPU latency: 44.9529 ms - Host latency: 54.7431 ms (enqueue 0.611536 ms)
[09/02/2024-15:54:22] [I] Average on 10 runs - GPU latency: 45.0043 ms - Host latency: 54.798 ms (enqueue 0.63335 ms)
[09/02/2024-15:54:22] [I] Average on 10 runs - GPU latency: 45.1035 ms - Host latency: 54.8934 ms (enqueue 0.606067 ms)
[09/02/2024-15:54:22] [I] Average on 10 runs - GPU latency: 44.8998 ms - Host latency: 54.6919 ms (enqueue 0.604956 ms)
export LD_LIBRARY_PATH=/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH
export LD_LIBRARY_PATH=/data/tensortrt/TensorRT-8.6.1.6/lib:$LD_LIBRARY_PATH
cd /data/tensortrt/TensorRT-8.6.1.6/bin/
/data/tensortrt/TensorRT-8.6.1.6/bin/trtexec \
    --onnx=/data/model/net_g_665000_64_32_1920_1080.onnx \
    --fp16 \
    --workspace=4096 \
    --minShapes=input:1x3x1080x1920 \
    --optShapes=input:1x3x1080x1920 \
    --maxShapes=input:1x3x1080x1920 \
    --saveEngine=/data/model/net_g_665000_64_32_1920_1080_1_1_1.trt
