import os
import pandas as pd
import sys
sys.path.append('./src')
from config.common import *
from buildData.buildFolder import output_path
cls_ids = {}

for doc in os.listdir(output_path):
    print(doc)
    if doc == 'sc_datasets': continue
    for file in os.listdir(os.path.join(output_path, doc, 'labels')):
        file_path = os.path.join(output_path, doc, 'labels', file)
        
        with open(file_path, mode='r', encoding='utf-8') as f:
            for line in f.readlines():
                cls_id = line.split(' ')[0]
                if cls_id not in cls_ids:
                    cls_ids.update({cls_id: 0})
                else:
                    cls_ids[cls_id] += 1


        # data = pd.read_csv(file_path, sep=' ', names=['a', 'b' , 'c', 'd', 'e'])
        # data['a'] = data['a'].apply(lambda x: str(int(x)-1))

        # data.to_csv(file_path, header=False, index=False)


print(cls_ids)



