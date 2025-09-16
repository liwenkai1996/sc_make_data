file_folder = '/mnt/nfs_105/fire_smoke/fire_smoke/fire_smoke/images/'
import os

def static_uniqe(file_folder):
    store_list = []
    count = 0
    for file_name_with_extension in os.listdir(file_folder):
        file_name = os.path.splitext(file_name_with_extension)[0]
        actual_name = file_name.split('_')[-1]
        if(actual_name not in store_list):
            store_list.append(actual_name)
        else:
            count+=1
    print(len(store_list),count)
static_uniqe(file_folder)