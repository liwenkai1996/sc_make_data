import os


def compare_image_folders(folder1, folder2):
    """
    比较两个文件夹中的图片名称是否完全一致，通过遍历判断是否在列表的方式
    """
    image_names_list1 = []
    # 遍历第一个文件夹，获取所有图片文件名并存入列表
    for root, dirs, files in os.walk(folder1):
        for file in files:
            image_names_list1.append(file)

    # 遍历第二个文件夹，判断其图片文件名是否在前面的列表中
    for root, dirs, files in os.walk(folder2):
        for file in files:
            print(file)
            if file not in image_names_list1:
                return False

    return True


# 替换为实际的两个文件夹路径
folder_path_1 = "/mnt/nfs_105/dataset/visDrone_test/output/sc_datasets/val/images/"
folder_path_2 = "/mnt/nfs_105/dataset/visDrone_test/output/sc_datasets+one/val/images/"

result = compare_image_folders(folder_path_1, folder_path_2)
if result:
    print("两个文件夹中的图片名称完全一样")
else:
    print("两个文件夹中的图片名称不完全一样")