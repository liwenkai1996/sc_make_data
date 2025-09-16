import cv2 
import tensorrt as trt
import json


# args
simplify = True
verbose = False
dynamic = True
half = False
workspace = 4
shape = (1, 3, 1088, 1920)

# f = '/home/model/v6/best_197_1_1088_1920_simplify_dynamic.engine'  # TensorRT engine file
# f_onnx = '/home/model/v6/best_197_1088_1920.onnx'

# shape = (1, 3, 2560, 2560)

f = '/home/model/od/yolov8_obb/v1/v1.3/best-yolov8-obb-p2-rfb-multiseam_1088x1920_dynamic_simplify_fp16_1_1_1.engine'  # TensorRT engine file
f_onnx = '/home/model/od/yolov8_obb/v1/v1.3/best.onnx'

logger = trt.Logger(trt.Logger.INFO)
if verbose:
    logger.min_severity = trt.Logger.Severity.VERBOSE

builder = trt.Builder(logger)
config = builder.create_builder_config()
# config.max_workspace_size = workspace * 1 << 30
# config.set_memory_pool_limit(trt.MemoryPoolType.WORKSPACE, workspace << 30)  # fix TRT 8.4 deprecation notice

flag = (1 << int(trt.NetworkDefinitionCreationFlag.EXPLICIT_BATCH))
network = builder.create_network(flag)
parser = trt.OnnxParser(network, logger)
if not parser.parse_from_file(f_onnx):
    raise RuntimeError(f'failed to load ONNX file: {f_onnx}')

inputs = [network.get_input(i) for i in range(network.num_inputs)]
outputs = [network.get_output(i) for i in range(network.num_outputs)]
for inp in inputs:
    print(f'onnx input "{inp.name}" with shape{inp.shape} {inp.dtype}')
for out in outputs:
    print(f'onnx output "{out.name}" with shape{out.shape} {out.dtype}')

if dynamic:
    if shape[0] <= 1:
        print(f"onnx WARNING ⚠️ 'dynamic=True' model requires max batch size, i.e. 'batch=16'")
    profile = builder.create_optimization_profile()
    for inp in inputs:
        profile.set_shape(inp.name, (1, *shape[1:]), (max(1, shape[0] // 2), *shape[1:]), shape)
    config.add_optimization_profile(profile)

print(
    f'onnx building FP{16 if builder.platform_has_fast_fp16 and half else 32} engine as {f}')
if builder.platform_has_fast_fp16 and half:
    config.set_flag(trt.BuilderFlag.FP16)

# Write file
with builder.build_engine(network, config) as engine, open(f, 'wb') as t:
    # Metadata
    # meta = json.dumps(metadata)
    # t.write(len(meta).to_bytes(4, byteorder='little', signed=True))
    # t.write(meta.encode())
    # Model
    t.write(engine.serialize())

# return f, None