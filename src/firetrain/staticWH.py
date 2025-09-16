from pathlib import Path
import cv2
import pandas as pd


# root_path = r'/mnt/nfs_105/fire_smoke/fier_smoke2/DFS/fireDetectVOCfinal/JPEGImages'
root_path = r'/mnt/nfs_105/fire_smoke/fire_smoke/fire_smoke/images'

h_list = []
w_list = []
for file in Path(root_path).iterdir():
    file_path = file.absolute().__str__()

    img = cv2.imread(file_path)
    h, w = img.shape[:2]

    h_list.append(h)
    w_list.append(w)

df = pd.DataFrame({
    'h': h_list,
    'w': w_list
})

df.to_csv(r''./src'/train/staticWH_001.csv', index=False, header=True)





