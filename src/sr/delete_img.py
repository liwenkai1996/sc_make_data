import os

def delete_images_from_xml(images_folder, xml_folder):
    # 获取 XML 文件夹中的所有文件名
    xml_files = [f for f in os.listdir(xml_folder) if f.endswith('.xml')]
    
    # 遍历 XML 文件
    for xml_file in xml_files:
        # 构造图片文件名（假设图片扩展名为 .jpg 或 .png）
        base_name = os.path.splitext(xml_file)[0]  # 去掉 .xml 扩展名
        image_files = [f"{base_name}.jpg", f"{base_name}.png"]  # 可能的图片扩展名
        
        for image_file in image_files:
            image_path = os.path.join(images_folder, image_file)
            
            # 如果图片文件存在，则删除它
            if os.path.exists(image_path):
                os.remove(image_path)
                print(f"Deleted: {image_path}")
            else:
                print(f"File not found: {image_path}")

# 设置文件夹路径
images_folder = '/mnt/nfs_105/dataset/sr/perDrone/'
xml_folder = '/mnt/nfs_105/dataset/sr/perDrone/'

# 调用函数
delete_images_from_xml(images_folder, xml_folder)
