import os
import shutil
from multiprocessing import Pool
import statistics
from multiprocessing import Pool
def process_line(line, median, root_path, out_path, name):
    try:
        line = line.strip().split(',')
        file_name = line[0]
        brenner_value = line[1]
        print(file_name)
        if int(brenner_value) > median:
            img_path = os.path.join(root_path, file_name)
            img_out = os.path.join(out_path, f"{name}_{file_name}")
            shutil.copy(img_path, img_out)
            return f"Copied {file_name} to {img_out}"
        else:
            return f"Skipping {file_name} (brenner value too high)"
    except Exception as e:
        print("An error occurred:", e)

def calculate_median_out(csv_file, percentile=50):
    percentile = 100-percentile
    out_values = []

    with open(csv_file, mode='r', encoding='utf-8') as f:
        lines = f.readlines()

    for line in lines:
        line = line.strip().split(',')
        brenner_value = int(line[1])
        out_values.append(brenner_value)

    if out_values:
        out_values.sort()
        idx = int(len(out_values) * (percentile / 100.0))  # 计算固定比例数据的位置索引
        return out_values[idx]
    else:
        return None


def main():
    name = '4b8d772d9775f9d6eb1cf44aca850ba1'    #percentile=1
    name = '148a386f3aea47b10b3fc0322475138a'    #percentile=4
    name = 'ba0b540056881d2a53891c60cdda97e7'    #percentile=1.5
    name = 'bf7f01432e13425ca454a210760689a9'    #percentile=1
    name = 'gongdi'   #percentile=30
    name = 'yzc_add_new' #percentile=30
    name = 'zengceng'  #percentile=50
    name = 'yzc'  #percentile=30
    name = 'zengceng_add_new'  #percentile=0.5
    name = 'yzc_2024082718'  #percentile=14
    name = 'zc_2024082718'  #percentile=10
    out_name = f"{name}_brenner"
    out_path = f"/home/data/sr/final/{out_name}"
    csv_path = f"/home/data/sr/brennerLog/{name}_brenner_outputs.csv"
    
    # root_path = f"/home/data/sr/raw/frame/{name}"
    root_path = f"/home/data/sr/raw/{name}"
    percentile = 10
    if not os.path.exists(out_path):
        os.makedirs(out_path)

    threshold = calculate_median_out(csv_path,percentile=percentile)    #10就是保留10%的数据
    print(threshold)
    with open(csv_path, mode='r', encoding='utf-8') as f:
        lines = f.readlines()

    pool = Pool(50)
    pool.starmap(process_line, [(line,threshold, root_path, out_path, name) for line in lines])
    pool.close()
    pool.join()



if __name__ == '__main__':
    main()
