import tensorrt as trt
import os
import sys

def build_engine(onnx_file_path, engine_file_path, fp16_mode=False, max_workspace_size=8):
    """
    将 ONNX 模型转换为 TensorRT engine，增强兼容性
    """
    # 创建日志记录器
    logger = trt.Logger(trt.Logger.INFO)  # 改为INFO级别以获取更多调试信息
    
    # 创建构建器
    builder = trt.Builder(logger)
    
    # 创建网络定义
    network = builder.create_network(1 << int(trt.NetworkDefinitionCreationFlag.EXPLICIT_BATCH))
    
    # 创建 ONNX 解析器
    parser = trt.OnnxParser(network, logger)
    
    # 设置构建配置
    config = builder.create_builder_config()
    # TensorRT 10.x使用set_memory_pool_limit替代max_workspace_size
    try:
        config.set_memory_pool_limit(trt.MemoryPoolType.WORKSPACE, max_workspace_size << 30)
    except AttributeError:
        # 兼容旧版本
        config.max_workspace_size = max_workspace_size << 30
    
    # 设置优化级别 - 兼容TensorRT 10.x
    try:
        config.set_flag(trt.BuilderFlag.DEBUG)
        print("✓ DEBUG模式启用")
    except AttributeError:
        print("⚠️ DEBUG模式不可用")
    
    # 尝试启用FP16
    if fp16_mode and builder.platform_has_fast_fp16:
        try:
            config.set_flag(trt.BuilderFlag.FP16)
            print("✓ FP16模式启用")
        except AttributeError:
            print("⚠️ FP16模式不可用")
    else:
        print("使用FP32模式")
        try:
            if config.get_flag(trt.BuilderFlag.FP16):
                config.clear_flag(trt.BuilderFlag.FP16)
        except AttributeError:
            pass
    
    # 设置策略 - 兼容TensorRT 10.x
    try:
        config.set_flag(trt.BuilderFlag.STRICT_TYPES)
        print("✓ 严格类型检查启用")
    except AttributeError:
        print("⚠️ 严格类型检查不可用")
    
    # 解析 ONNX 文件
    print(f"Parsing ONNX file: {onnx_file_path}")
    with open(onnx_file_path, 'rb') as model:
        if not parser.parse(model.read()):
            print('ERROR: Failed to parse the ONNX file.')
            for error in range(parser.num_errors):
                print(f"Parser error {error}: {parser.get_error(error)}")
            return None
    
    print("ONNX parsing successful")
    
    # 尝试构建引擎 - 兼容TensorRT 10.x
    try:
        print("Building TensorRT engine...")
        # TensorRT 10.x使用build_serialized_network
        try:
            serialized_engine = builder.build_serialized_network(network, config)
            if serialized_engine is None:
                print('ERROR: Failed to build the engine.')
                return None
            
            print("Engine built successfully")
            
            # 直接保存序列化的引擎
            with open(engine_file_path, "wb") as f:
                f.write(serialized_engine)
            
            print(f"✓ 引擎保存到: {engine_file_path}")
            return "success"  # 返回成功标志
            
        except AttributeError:
            # 兼容旧版本的build_engine
            engine = builder.build_engine(network, config)
            if engine is None:
                print('ERROR: Failed to build the engine.')
                return None
            
            print("Engine built successfully")
            
            # 保存引擎到文件
            with open(engine_file_path, "wb") as f:
                f.write(engine.serialize())
            
            print(f"✓ 引擎保存到: {engine_file_path}")
            return engine
        
    except Exception as e:
        print(f"Error during engine building: {e}")
        return None

def build_engine_with_fallback(onnx_file_path, engine_file_path, fp16_mode=False):
    """
    带回退策略的引擎构建
    """
    print("Attempting to build engine with standard settings...")
    engine = build_engine(onnx_file_path, engine_file_path, fp16_mode, max_workspace_size=8)
    
    if engine is None:
        print("Standard build failed, trying with larger workspace...")
        engine = build_engine(onnx_file_path, engine_file_path, fp16_mode, max_workspace_size=16)
    
    if engine is None:
        print("Large workspace build failed, trying with minimal settings...")
        engine = build_engine(onnx_file_path, engine_file_path, fp16_mode=False, max_workspace_size=4)
    
    return engine

# 使用示例
if __name__ == "__main__":
    onnx_file_path = "/home/work/liwenkai/sc_make_data/output/inference_model.sim.onnx"
    engine_file_path = "/home/work/liwenkai/sc_make_data/output/inference_model_16.engine"
    
    # 检查文件是否存在
    if not os.path.exists(onnx_file_path):
        print(f"ONNX file not found: {onnx_file_path}")
        sys.exit(1)
    
    print(f"Building engine from: {onnx_file_path}")
    print(f"Output engine: {engine_file_path}")
    
    # 尝试构建引擎
    engine = build_engine_with_fallback(onnx_file_path, engine_file_path, fp16_mode=True)
    
    if engine:
        print("Engine build successful!")
    else:
        print("All engine build attempts failed.")
        print("Consider:")
        print("1. Simplifying the ONNX model")
        print("2. Using a different TensorRT version")
        print("3. Checking if the model contains unsupported operations")