
import os
input_path = r'/mnt/nfs_105/dataset/'
output_path = r'/mnt/nfs_105/dataset_amend/'
label_path = os.path.join(input_path, 'handle_label')


output_path = os.path.join(output_path, 'output')
os.makedirs(output_path, exist_ok=True)
# 其中zoom的图片不需要切图，cut只有visdrone有，但是该数据集没有color
'raw , flipped, color ,cut, zoom'
floder_name = 'raw'

dianli_img_path = os.path.join(input_path, 'dianli', floder_name)
dianli_label_path = os.path.join(label_path, 'dianli', floder_name)
dianli_img_output_path = os.path.join(output_path, 'dianli', 'datasets')
dianli_label_output_path = os.path.join(output_path, 'dianli', 'labels')
os.makedirs(dianli_img_output_path, exist_ok=True)
os.makedirs(dianli_label_output_path, exist_ok=True)

gongdi_img_path = os.path.join(input_path, 'gongdi', floder_name)
gongdi_label_path = os.path.join(label_path, 'gongdi', floder_name)
gongdi_img_output_path = os.path.join(output_path, 'gongdi', 'datasets')
gongdi_label_output_path = os.path.join(output_path, 'gongdi', 'labels')
os.makedirs(gongdi_img_output_path, exist_ok=True)
os.makedirs(gongdi_label_output_path, exist_ok=True)

other_img_path = os.path.join(input_path, 'other', floder_name)
other_label_path = os.path.join(label_path, 'other', floder_name)
other_img_output_path = os.path.join(output_path, 'other', 'datasets')
other_label_output_path = os.path.join(output_path, 'other', 'labels')
os.makedirs(other_img_output_path, exist_ok=True)
os.makedirs(other_label_output_path, exist_ok=True)

soda_img_path = os.path.join(input_path, 'soda', floder_name)
soda_label_path = os.path.join(label_path, 'soda', floder_name)
soda_img_output_path = os.path.join(output_path, 'soda', 'datasets')
soda_label_output_path = os.path.join(output_path, 'soda', 'labels')
os.makedirs(soda_img_output_path, exist_ok=True)
os.makedirs(soda_label_output_path, exist_ok=True)

visDrone_img_path = os.path.join(input_path, 'visDrone', floder_name)
visDrone_label_path = os.path.join(label_path, 'visDrone', floder_name)
visDrone_img_output_path = os.path.join(output_path, 'visDrone', 'datasets')
visDrone_label_output_path = os.path.join(output_path, 'visDrone', 'labels')
os.makedirs(visDrone_img_output_path, exist_ok=True)
os.makedirs(visDrone_label_output_path, exist_ok=True)

background_img_path = os.path.join(input_path, 'background', floder_name)
background_label_path = os.path.join(label_path, 'background', floder_name)
background_img_output_path = os.path.join(
    output_path, 'background', 'datasets')
background_label_output_path = os.path.join(
    output_path, 'background', 'labels')
os.makedirs(background_img_output_path, exist_ok=True)
os.makedirs(background_label_output_path, exist_ok=True)
