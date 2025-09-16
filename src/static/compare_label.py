import os
import xml.etree.ElementTree as ET
import csv

def parse_xml(file_path):
    """解析 XML 文件并返回标签框体的字典"""
    tree = ET.parse(file_path)
    root = tree.getroot()
    
    boxes = {}
    for obj in root.findall('object'):
        label = obj.find('name').text
        bbox = obj.find('bndbox')
        xmin = int(float(bbox.find('xmin').text))
        ymin = int(float(bbox.find('ymin').text))
        xmax = int(float(bbox.find('xmax').text))
        ymax = int(float(bbox.find('ymax').text))
        if label not in boxes:
            boxes[label] = []
        boxes[label].append((xmin, ymin, xmax, ymax))
    
    return boxes

def iou(boxA, boxB):
    """计算两个框体的 IOU"""
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])
    
    interArea = max(0, xB - xA + 1) * max(0, yB - yA + 1)
    boxAArea = (boxA[2] - boxA[0] + 1) * (boxA[3] - boxA[1] + 1)
    boxBArea = (boxB[2] - boxB[0] + 1) * (boxB[3] - boxB[1] + 1)
    
    iou_value = interArea / float(boxAArea + boxBArea - interArea)
    return iou_value

def compare_labels(boxes1, boxes2, thredhold=0.9):
    """比较两个 XML 文件中的标签框体"""
    mismatched_labels = 0
    label_changes = []
    
    # 处理新标签和新框体
    for label2, boxes2_list in boxes2.items():
        if label2 not in boxes1:
            # 新标签：第二个 XML 文件中存在但第一个 XML 文件中不存在
            mismatched_labels += len(boxes2_list)
            for box2 in boxes2_list:
                label_changes.append((label2, box2))
        else:
            # 标签在两个 XML 文件中都存在，检查框体
            boxes1_list = boxes1[label2]
            for box2 in boxes2_list:
                matched = False
                for box1 in boxes1_list:
                    if iou(box1, box2) > thredhold:
                        matched = True
                        break
                if not matched:
                    mismatched_labels += 1
                    label_changes.append((label2, box2))


    return mismatched_labels, label_changes

def write_to_csv(results, output_file):
    """将结果写入 CSV 文件"""
    with open(output_file, 'w', newline='') as csvfile:
        fieldnames = ['File Name', 'Mismatch Count', 'Labels']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for result in results:
            writer.writerow(result)

def main(dir1, dir2, output_csv):
    """主函数：遍历两个目录，比较 XML 文件并将结果写入 CSV"""
    files1 = {f for f in os.listdir(dir1) if f.endswith('.xml')}
    files2 = {f for f in os.listdir(dir2) if f.endswith('.xml')}
    
    common_files = files1.intersection(files2)
    
    results = []
    total_mismatches = 0
    thredhold = 0.9
    for file in common_files:
        file1_path = os.path.join(dir1, file)
        file2_path = os.path.join(dir2, file)
        
        boxes1 = parse_xml(file1_path)
        boxes2 = parse_xml(file2_path)
        
        mismatches, label_changes = compare_labels(boxes1, boxes2,thredhold)
        if mismatches > 0:
            print(f"Mismatch found in file: {file} (Count: {mismatches})")
            total_mismatches += mismatches
            results.append({
                'File Name': file,
                'Mismatch Count': mismatches,
                'Labels': ', '.join(f"{label}: {box}" for label, box in label_changes)
            })
    
    write_to_csv(results, output_csv)
    print(f"Total mismatches: {total_mismatches}")
    print(f"Results written to {output_csv}")

# 使用示例：dir1 和 dir2 替换为你的实际目录路径，output_csv 替换为你要输出的 CSV 文件路径
name = 'gongdi'   #3519
name = 'zengceng' # 836
name = 'yzc' #115 
dir1 = rf'/mnt/nfs_105/label_company/20240718/old/{name}/raw/'
dir2 = rf'/mnt/nfs_105/label_company/20240718/label_company/{name}/'
output_csv = rf'/mnt/nfs_105/label_company/20240718/label_company/{name}.csv'
main(dir1, dir2, output_csv)
