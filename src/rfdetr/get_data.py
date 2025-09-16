#!/usr/bin/env python3
"""
数据文件复制工具
根据label文件中的文件名列表，将对应的dataset文件复制到输出路径
"""

import os
import shutil
from pathlib import Path
import sys
import multiprocessing as mp
from multiprocessing import Pool
from concurrent.futures import ProcessPoolExecutor, as_completed
import time

# 强制刷新输出
import sys
sys.stdout.reconfigure(line_buffering=True)





def get_image_files(image_path, extensions):
    """
    获取图片文件夹中的所有图片文件
    
    Args:
        image_path (str): 图片文件夹路径
        extensions (list): 支持的文件扩展名
        
    Returns:
        dict: {filename: filepath} 的映射
    """
    image_files = {}
    image_path = Path(image_path)
    
    if not image_path.exists():
        print(f"错误: 图片路径不存在 {image_path}")
        return image_files
    
    # 遍历图片文件夹中的所有文件
    for file_path in image_path.rglob('*'):
        if file_path.is_file():
            file_ext = file_path.suffix.lower()
            if file_ext in extensions:
                # 获取不带扩展名的文件名
                filename = file_path.stem
                image_files[filename] = str(file_path)
    
    return image_files


def get_xml_files(xml_path):
    """
    获取XML文件夹中的所有XML文件
    
    Args:
        xml_path (str): XML文件夹路径
        
    Returns:
        dict: {filename: filepath} 的映射
    """
    xml_files = {}
    xml_path = Path(xml_path)
    
    if not xml_path.exists():
        print(f"错误: XML路径不存在 {xml_path}")
        return xml_files
    
    # 遍历XML文件夹中的所有XML文件
    for file_path in xml_path.glob('*.xml'):
        if file_path.is_file():
            # 获取不带扩展名的文件名
            filename = file_path.stem
            xml_files[filename] = str(file_path)
    
    return xml_files


def find_matching_pairs(image_files, xml_files):
    """
    查找匹配的图片和XML文件对
    
    Args:
        image_files (dict): 图片文件映射
        xml_files (dict): XML文件映射
        
    Returns:
        list: [(image_path, xml_path), ...] 的文件对列表
    """
    matched_pairs = []
    
    for image_name, image_path in image_files.items():
        if image_name in xml_files:
            xml_path = xml_files[image_name]
            matched_pairs.append((image_path, xml_path))
    
    return matched_pairs


def copy_single_file_pair(image_path, xml_path, output_image_path, output_xml_path):
    """
    复制单个文件对（用于多进程）
    
    Args:
        image_path (str): 图片文件路径
        xml_path (str): XML文件路径
        output_image_path (str): 图片输出路径
        output_xml_path (str): XML输出路径
        
    Returns:
        tuple: (success, filename, error_message)
    """
    
    try:
        # 复制图片文件
        image_source = Path(image_path)
        image_dest = Path(output_image_path) / image_source.name
        shutil.copy2(image_source, image_dest)
        
        # 复制XML文件
        xml_source = Path(xml_path)
        xml_dest = Path(output_xml_path) / xml_source.name
        shutil.copy2(xml_source, xml_dest)
        
        # 在进程内部也打印日志
        print(f"进程 {os.getpid()}: 已复制 {image_source.name}", flush=True)
        
        return (True, image_source.name, None)
        
    except Exception as e:
        error_msg = str(e)
        print(f"进程 {os.getpid()}: 复制失败 {image_source.name if 'image_source' in locals() else 'unknown'} - {error_msg}", flush=True)
        return (False, image_source.name if 'image_source' in locals() else 'unknown', error_msg)


def copy_matched_files_parallel(matched_pairs, output_image_path, output_xml_path, max_workers=None):
    """
    使用多进程复制匹配的文件对（使用Pool格式）
    
    Args:
        matched_pairs (list): 文件对列表
        output_image_path (str): 图片输出路径
        output_xml_path (str): XML输出路径
        max_workers (int): 最大进程数，默认为CPU核心数
        
    Returns:
        int: 成功复制的文件对数量
    """
    # 创建输出目录
    Path(output_image_path).mkdir(parents=True, exist_ok=True)
    Path(output_xml_path).mkdir(parents=True, exist_ok=True)
    
    if max_workers is None:
        max_workers = min(mp.cpu_count(), len(matched_pairs))
    
    # 如果文件数量很少，减少进程数
    if len(matched_pairs) < max_workers:
        max_workers = min(len(matched_pairs), 4)  # 最多4个进程
        print(f"文件数量较少，调整为 {max_workers} 个进程")
    
    # 如果文件数量非常少，使用更少的进程
    if len(matched_pairs) <= 10:
        max_workers = 2
        print(f"文件数量很少，使用 {max_workers} 个进程")
    
    # 准备参数
    args_list = [(image_path, xml_path, output_image_path, output_xml_path) 
                 for image_path, xml_path in matched_pairs]
    
    total_files = len(matched_pairs)
    
    print(f"开始多进程复制，使用 {max_workers} 个进程，总共 {total_files} 个文件...")
    print(f"第一个文件示例: {matched_pairs[0][0]} -> {matched_pairs[0][1]}")
    
    # 测试第一个文件
    if total_files > 0:
        print(f"测试第一个文件复制...")
        test_result = copy_single_file_pair(*args_list[0])
        print(f"测试结果: {test_result}")
    
    start_time = time.time()
    
    # 使用Pool格式的多进程
    pool = Pool(max_workers)
    
    try:
        print(f"正在提交 {len(args_list)} 个复制任务到 {max_workers} 个进程...")
        
        # 使用starmap执行多进程任务
        results = pool.starmap(copy_single_file_pair, args_list)
        
        print(f"所有任务已完成，正在统计结果...")
        
        # 统计结果
        copied_count = 0
        failed_count = 0
        
        for i, (success, filename, error) in enumerate(results):
            if success:
                print(f"✓ [{i+1}/{total_files}] 已复制: {filename}", flush=True)
                copied_count += 1
            else:
                print(f"✗ [{i+1}/{total_files}] 失败: {filename} - {error}", flush=True)
                failed_count += 1
        
    except Exception as e:
        print(f"❌ 多进程执行出错: {e}", flush=True)
        copied_count = 0
        failed_count = total_files
    
    finally:
        # 关闭进程池
        pool.close()
        pool.join()
    
    end_time = time.time()
    print(f"复制完成，耗时: {end_time - start_time:.2f}秒")
    print(f"成功: {copied_count}, 失败: {failed_count}")
    
    return copied_count





def main():
    # 基础路径配置
    IMAGE_BASE_PATH = "/workspace/liling/data/dataset/"
    XML_BASE_PATH = "/workspace/liling/data/dataset/handle_label/"
    
    # 指定文件夹名称列表
    FOLDER_NAMES = [
        # "xn_video",
        # "xn_vague",
        # "perDrone",
        # "dianli",
        "yzc_images_add",
        # "ltgs",
        "yzc_images",
        "zengceng",
        # "gongdi",
        # "yzc_video",
        # "visDrone",
        # "highway",
        # "cow",
        # "sheep",
        # "fireSmoke",
        
    ]
    
    # 输出路径配置
    OUTPUT_IMAGE_PATH = "/workspace/data1/dataset_vit/yzc_zc_test/yzc_zc_vit_test/images/"
    OUTPUT_XML_PATH = "/workspace/data1/dataset_vit/yzc_zc_test/yzc_zc_vit_test/labels/"
    
    # 支持的文件扩展名
    SUPPORTED_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif','.PNG','.JPG','JPEG']
    
    # 多进程配置
    MAX_WORKERS = 48  # 最大进程数
    
    # 生成完整路径列表
    IMAGE_PATHS = [os.path.join(IMAGE_BASE_PATH, folder_name, "images_raw") for folder_name in FOLDER_NAMES]
    XML_PATHS = [os.path.join(XML_BASE_PATH, folder_name, "labels_raw") for folder_name in FOLDER_NAMES]
    
    print("数据文件复制工具")
    print("=" * 50)
    print(f"图片基础路径: {IMAGE_BASE_PATH}")
    print(f"XML基础路径: {XML_BASE_PATH}")
    print(f"文件夹名称: {FOLDER_NAMES}")
    print(f"图片路径: {IMAGE_PATHS}")
    print(f"XML路径: {XML_PATHS}")
    print(f"图片输出路径: {OUTPUT_IMAGE_PATH}")
    print(f"XML输出路径: {OUTPUT_XML_PATH}")
    print(f"支持的文件扩展名: {SUPPORTED_EXTENSIONS}")
    print(f"最大进程数: {MAX_WORKERS}")
    print("-" * 50)
    
    # 收集所有图片文件
    all_image_files = {}
    for i, image_path in enumerate(IMAGE_PATHS):
        print(f"正在扫描图片文件夹 {i+1}/{len(IMAGE_PATHS)}: {image_path}")
        image_files = get_image_files(image_path, SUPPORTED_EXTENSIONS)
        if image_files:
            all_image_files.update(image_files)
            print(f"从 {image_path} 中找到 {len(image_files)} 个图片文件")
        else:
            print(f"警告: 在 {image_path} 中没有找到图片文件")
    
    if not all_image_files:
        print("错误: 没有找到任何图片文件")
        sys.exit(1)
    
    print(f"总共找到 {len(all_image_files)} 个图片文件")
    
    # 收集所有XML文件
    all_xml_files = {}
    for i, xml_path in enumerate(XML_PATHS):
        print(f"正在扫描XML文件夹 {i+1}/{len(XML_PATHS)}: {xml_path}")
        xml_files = get_xml_files(xml_path)
        if xml_files:
            all_xml_files.update(xml_files)
            print(f"从 {xml_path} 中找到 {len(xml_files)} 个XML文件")
        else:
            print(f"警告: 在 {xml_path} 中没有找到XML文件")
    
    if not all_xml_files:
        print("错误: 没有找到任何XML文件")
        sys.exit(1)
    
    print(f"总共找到 {len(all_xml_files)} 个XML文件")
    
    # 查找匹配的文件对
    print("正在查找匹配的文件对...")
    matched_pairs = find_matching_pairs(all_image_files, all_xml_files)
    
    if not matched_pairs:
        print("错误: 没有找到匹配的文件对")
        sys.exit(1)
    
    print(f"找到 {len(matched_pairs)} 个匹配的文件对")
    
    # 复制文件
    print("正在复制文件...")
    copied_count = copy_matched_files_parallel(matched_pairs, OUTPUT_IMAGE_PATH, OUTPUT_XML_PATH, MAX_WORKERS)
    
    print("-" * 50)
    print(f"复制完成! 成功复制 {copied_count} 个文件对")
    print(f"图片复制到: {OUTPUT_IMAGE_PATH}")
    print(f"XML复制到: {OUTPUT_XML_PATH}")


if __name__ == "__main__":
    main()
