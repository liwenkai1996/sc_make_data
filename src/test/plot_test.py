import sys
sys.path.append('./src')
from tools.imgTools import draw_boxes_from_xml_folder,draw_box_from_txt_folder,draw_box_from_predict_txt_folder,draw_box_from_obb_txt_folder
from tools.fileTools import make_dir

fold_name = 'yzc_zoom_images_20250627'

def xml_plot():
    # image_folder = fr'/mnt/nfs_105/dataset_new/{fold_name}/images_raw/'
    # xml_folder = fr'/mnt/nfs_105/dataset_new/handle_label/{fold_name}/labels_raw/'
    # image_folder = fr'/hdd/datasets/caiji_output/'
    # xml_folder = fr'/hdd/datasets/caiji_xml/'
    
    # image_folder = fr'/mnt/nfs_105/dataset_new/visDrone/images_raw/'
    # xml_folder = fr'/mnt/nfs_105/dataset/labels_revise/visDrone/labels_diff_revise_output/'
    # xml_folder = fr'/mnt/nfs_105/dataset_new/handle_label/visDrone/old/labels_combine/'
    # xml_folder = fr'/mnt/nfs_105/dataset/visDrone_test/handle_label/visDrone/labels_raw/'
    
    # image_folder = '/workspace/data1/caiji/caiji/images_vague'
    # xml_folder = '/workspace/data1/caiji/handle_label/caiji/labels_vague'
    # image_folder = '/workspace/liling/data/dataset/ltgs/images_vague/'
    image_folder = rf'/mnt/nfs_105/dataset_new/{fold_name}/images_raw'
    xml_folder = rf'/mnt/nfs_105/dataset_new/handle_label/{fold_name}/labels_raw'
    
    output_folder = fr'./{fold_name}'
    make_dir(output_folder)
    draw_boxes_from_xml_folder(image_folder, xml_folder, output_folder)
    
    
def txt_plot():
    image_folder = '/mnt/nfs_105/yx/public_dataset/img'
    label_folder = '/mnt/nfs_105/yx/public_dataset/txt'
    save_floder = '/home/work/liwenkai/yxgame/process/bike'
    make_dir(save_floder)
    draw_box_from_txt_folder(image_folder, label_folder, save_floder)
    # draw_box_from_predict_txt_folder(image_folder, label_folder, save_floder)
    
def obb_txt_plot():
    key = 'caiji'
    image_folder = rf'/workspace/data1/dataset_obb/output/{key}/datasets/'
    label_folder = rf'/workspace/data1/dataset_obb/output/{key}/labels/'
    save_floder = '/workspace/liling/code/sc_make_data/res'
    make_dir(save_floder)
    draw_box_from_obb_txt_folder(image_folder, label_folder, save_floder)
    

if __name__ == '__main__':
    xml_plot()
    # txt_plot()
    # obb_txt_plot()

    


