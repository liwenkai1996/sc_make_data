from tools import *

import pickle
def load_data_dict(path):
    data_dict = {}
    for file_id, file_name, file_path in iter_file_id(path):
        if file_name.endswith('res'):
            with open(file_path, 'rb') as f:
                pickle_data = pickle.load(f)
                data_dict[file_id] = pickle_data
    return data_dict    

data_dict = load_data_dict(r'/home/work/liwenkai/sc_make_data/src/datasets_tools/diff_res')
key = 'ltgs'
data_pack = data_dict[rf'{key}_iter_diff_revise']
for item in data_pack:
    if(item.img_name!= '0b2dbe2945c4b86ea94c92620f9353c8.jpeg'):
        continue
    
    print(item.img_name,item)