import os
import shutil

# 遍历文件夹，获取所有文件夹的名称和图片文件的名称
def get_folders_and_files(folder_path):
    folders = []
    files = []
    for root, dirs, filenames in os.walk(folder_path):
        for folder in dirs:
            folders.append(folder)
        for file in filenames:
            files.append(file)
    return folders, files

# 比较文件夹名称，找出相同的文件夹名称
def get_common_folders(folder1, folder2):
    common_folders = set(folder1) & set(folder2)
    return common_folders

# 比较图片文件的名称，只保留在第一个文件夹中存在的图片文件
def copy_files(folder1, folder2, common_folders, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    for folder in common_folders:
        print(folder)
        files1 = os.listdir(os.path.join(folder1, folder))
        files2 = os.listdir(os.path.join(folder2, folder))
        if len(files1) > len(files2):
            for file in files2:
                shutil.copy(os.path.join(folder1, folder, file), os.path.join(output_folder, file))
        else:
            for file in files1:
                shutil.copy(os.path.join(folder2, folder, file), os.path.join(output_folder, file))

# 主程序
def main(folder1, folder2, output_folder):
    folders1, files1 = get_folders_and_files(folder1)
    folders2, files2 = get_folders_and_files(folder2)

    common_folders = get_common_folders(folders1, folders2)

    copy_files(folder1, folder2, common_folders, output_folder)



#改名称
# def rename_files(folder_path):
#     for root, dirs, files in os.walk(folder_path):
#         for dir in dirs:
#             for root2, dirs2, files2 in os.walk(os.path.join(root, dir)):
#                 for file in files2:
#                     if file.lower().endswith(".jpeg"):
#                         old_path = os.path.join(root2, file)
#                         new_path = os.path.join(root2, file.replace(".jpeg", ".jpg"))
#                         os.rename(old_path, new_path)
#                         print(f"Renamed {file} to {file.replace('.jpeg', '.jpg')}")



# folder_path = "/home/data/abnormal_data_extract/20241120/yzc_images_data/"
# rename_files(folder_path)




if __name__ == "__main__":
    # 调用主程序
    folder1 = '/home/data/abnormal_data_extract/20241120/yzc_images_data/'
    folder2 = '/home/data/abnormal_data_extract/20241120/yzc_images_data_predict/'
    output_folder = '/home/data/abnormal_data_extract/20241120/need_label_data/'
    main(folder1, folder2, output_folder)
