import os
import shutil
import random
from pathlib import Path
from multiprocessing import Pool
import time
from PIL import Image
import numpy as np

def make_square_image(image_path, output_path):
    """
    将图片填补成正方形，填补方向是右边或下边
    
    Args:
        image_path (str): 输入图片路径
        output_path (str): 输出图片路径
    """
    try:
        # 打开图片
        with Image.open(image_path) as img:
            # 转换为RGB模式（处理RGBA等其他模式）
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # 获取原始尺寸
            width, height = img.size
            
            # 计算正方形尺寸（取宽高的最大值）
            square_size = max(width, height)
            
            # 创建新的正方形图片（白色背景）
            square_img = Image.new('RGB', (square_size, square_size), (114, 114, 114))
            
            # 计算粘贴位置（左上角对齐）
            paste_x = 0
            paste_y = 0
            
            # 将原图粘贴到正方形图片上
            square_img.paste(img, (paste_x, paste_y))
            
            # 保存正方形图片
            square_img.save(output_path, quality=95)
            
            # 显示尺寸信息
            if width != height:
                print(f"  图片尺寸: {width}x{height} → {square_size}x{square_size} (填补方向: {'右边' if width < height else '下边'})")
            
            return True
            
    except Exception as e:
        print(f"处理图片失败 {image_path}: {e}")
        return False

def copy_single_file_pair(args):
    """
    复制单个文件对（用于多进程）
    
    Args:
        args: (src_img, dst_img, src_xml, dst_xml, img_file)
        
    Returns:
        tuple: (success, filename, error_message)
    """
    src_img, dst_img, src_xml, dst_xml, img_file = args
    
    try:
        # 将图片填补成正方形并保存
        if not make_square_image(src_img, dst_img):
            return (False, img_file, "图片处理失败")
        
        # 复制XML文件（如果存在）
        if os.path.exists(src_xml):
            shutil.copy2(src_xml, dst_xml)
        else:
            print(f"进程 {os.getpid()}: 警告 - 找不到对应的标签文件 {os.path.basename(src_xml)}")
        
        print(f"进程 {os.getpid()}: 已处理并复制 {img_file}", flush=True)
        return (True, img_file, None)
        
    except Exception as e:
        error_msg = str(e)
        print(f"进程 {os.getpid()}: 复制失败 {img_file} - {error_msg}", flush=True)
        return (False, img_file, error_msg)


def copy_files_parallel(file_list, a_dir, b_dir, output_dir, split_name, max_workers=None, make_square=False, separate_paths=False):
    """
    使用多进程复制文件
    
    Args:
        file_list (list): 文件列表
        a_dir (str): 图片源目录
        b_dir (str): 标签源目录
        output_dir (str): 输出目录
        split_name (str): 数据集分割名称 (train/valid/test)
        max_workers (int): 最大进程数
        make_square (bool): 是否将图片填补成正方形
        separate_paths (bool): 是否将图片和标签路径分开
    """
    if not file_list:
        print(f"{split_name} 数据集为空，跳过复制")
        return 0
    
    # 准备参数列表
    args_list = []
    for img_file in file_list:
        src_img = os.path.join(a_dir, img_file)
        if separate_paths:
            dst_img = os.path.join(output_dir, 'images', split_name, img_file)
        else:
            dst_img = os.path.join(output_dir, split_name, 'images', img_file)
        
        img_name = Path(img_file).stem
        xml_file = img_name + '.xml'
        src_xml = os.path.join(b_dir, xml_file)
        if separate_paths:
            dst_xml = os.path.join(output_dir, 'labels', split_name, xml_file)
        else:
            dst_xml = os.path.join(output_dir, split_name, 'labels', xml_file)
        
        args_list.append((src_img, dst_img, src_xml, dst_xml, img_file))
    
    # 设置进程数
    if max_workers is None:
        import multiprocessing as mp
        max_workers = min(mp.cpu_count(), len(args_list))
    
    # 如果文件数量很少，减少进程数
    if len(args_list) < max_workers:
        max_workers = min(len(args_list), 4)
        print(f"{split_name} 文件数量较少，调整为 {max_workers} 个进程")
    
    print(f"开始复制 {split_name} 数据集，使用 {max_workers} 个进程，总共 {len(args_list)} 个文件...")
    if make_square:
        print(f"启用正方形填补功能")
    
    start_time = time.time()
    
    # 使用Pool格式的多进程
    pool = Pool(max_workers)
    
    try:
        # 使用map执行多进程任务
        results = pool.map(copy_single_file_pair, args_list)
        
        # 统计结果
        success_count = sum(1 for success, _, _ in results if success)
        failed_count = len(results) - success_count
        
        print(f"{split_name} 数据集复制完成: 成功 {success_count}, 失败 {failed_count}")
        
    except Exception as e:
        print(f"❌ {split_name} 多进程执行出错: {e}", flush=True)
        success_count = 0
        failed_count = len(args_list)
    
    finally:
        # 关闭进程池
        pool.close()
        pool.join()
    
    end_time = time.time()
    print(f"{split_name} 复制耗时: {end_time - start_time:.2f}秒")
    
    return success_count


def create_dataset_split(a_dir, b_dir, output_dir, valid_ratio=0.025, test_ratio=0.025, max_workers=None, make_square=False, separate_paths=False):
    """
    划分数据集为train、valid、test（使用多进程）
    
    参数:
    a_dir: 图片目录路径
    b_dir: 标签(xml)目录路径
    output_dir: 输出目录路径
    valid_ratio: 验证集比例
    test_ratio: 测试集比例
    max_workers: 最大进程数
    make_square: 是否将图片填补成正方形
    separate_paths: 是否将图片和标签路径分开
    """
    
    if separate_paths:
        # 分别创建图片和标签的目录结构
        for split in ['train', 'valid', 'test']:
            # 创建图片目录
            os.makedirs(os.path.join(output_dir, 'images', split), exist_ok=True)
            # 创建标签目录
            os.makedirs(os.path.join(output_dir, 'labels', split), exist_ok=True)
        print(f"创建分离路径结构:")
        print(f"  {output_dir}/images/{{train,valid,test}}/")
        print(f"  {output_dir}/labels/{{train,valid,test}}/")
    else:
        # 创建原有的目录结构
        for split in ['train', 'valid', 'test']:
            os.makedirs(os.path.join(output_dir, split, 'images'), exist_ok=True)
            os.makedirs(os.path.join(output_dir, split, 'labels'), exist_ok=True)
        print(f"创建原有路径结构:")
        print(f"  {output_dir}/{{train,valid,test}}/{{images,labels}}/")
    
    # 获取所有图片文件
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.webp'}
    image_files = []
    
    for file in os.listdir(a_dir):
        if Path(file).suffix.lower() in image_extensions:
            image_files.append(file)
    
    # 随机打乱文件列表
    random.shuffle(image_files)
    
    # 计算各数据集大小
    total_count = len(image_files)
    valid_count = max(1, int(total_count * valid_ratio))
    test_count = max(1, int(total_count * test_ratio))
    train_count = total_count - valid_count - test_count
    
    print(f"总文件数: {total_count}")
    print(f"训练集: {train_count}, 验证集: {valid_count}, 测试集: {test_count}")
    
    # 划分数据集
    test_files = image_files[:test_count]
    valid_files = image_files[test_count:test_count + valid_count]
    train_files = image_files[test_count + valid_count:]
    
    # 使用多进程复制各数据集文件
    print("=" * 50)
    print("开始多进程复制文件...")
    
    train_success = copy_files_parallel(train_files, a_dir, b_dir, output_dir, 'train', max_workers, make_square, separate_paths)
    valid_success = copy_files_parallel(valid_files, a_dir, b_dir, output_dir, 'valid', max_workers, make_square, separate_paths)
    test_success = copy_files_parallel(test_files, a_dir, b_dir, output_dir, 'test', max_workers, make_square, separate_paths)
    
    print("=" * 50)
    print("数据集划分完成！")
    print(f"训练集: {train_success}/{len(train_files)} 文件")
    print(f"验证集: {valid_success}/{len(valid_files)} 文件")
    print(f"测试集: {test_success}/{len(test_files)} 文件")
    print(f"总计: {train_success + valid_success + test_success}/{total_count} 文件")


# 使用示例
if __name__ == "__main__":
    # 设置路径
    a_directory = r"/workspace/data1/dataset_vit/yzc_zc_test/yzc_zc_vit_test/images"  # 图片目录
    b_directory = r"/workspace/data1/dataset_vit/yzc_zc_test/yzc_zc_vit_test/labels"  # 标签目录
    output_directory = r"/workspace/data1/dataset_vit/yzc_zc_test/yzc_zc_vit_test/output"  # 输出目录
    
    # 设置随机种子以确保可重复性
    random.seed(42)
    
    # 执行数据集划分
    create_dataset_split(
        a_dir=a_directory,
        b_dir=b_directory,
        output_dir=output_directory,
        valid_ratio=0.05,
        test_ratio=0.05,
        max_workers=48,  # 设置进程数
        make_square=True,  # 启用正方形填补功能
        separate_paths=True  # 启用分离路径结构
    )
    
    # 路径结构说明：
    # 
    # 当 separate_paths=True 时，创建以下结构：
    # output/
    # ├── images/
    # │   ├── train/
    # │   ├── valid/
    # │   └── test/
    # └── labels/
    #     ├── train/
    #     ├── valid/
    #     └── test/
    #
    # 当 separate_paths=False 时，创建以下结构：
    # output/
    # ├── train/
    # │   ├── images/
    # │   └── labels/
    # ├── valid/
    # │   ├── images/
    # │   └── labels/
    # └── test/
    #     ├── images/
    #     └── labels/

