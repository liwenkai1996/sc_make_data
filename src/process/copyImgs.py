import os
import random
import shutil
import xml.etree.ElementTree as ET

def copy_random_images_and_xmls_with_condition(source_init_folder, save_init_folder, name, num_images, categories=[]):
    source_image_folder = rf'{source_init_folder}/{name}/raw'
    source_xml_folder = rf'{source_init_folder}/handle_label/{name}/combine'
    target_image_folder = rf'{save_init_folder}/{name}/raw'
    target_xml_folder = rf'{save_init_folder}/handle_label/{name}/raw'
    
    if not os.path.exists(rf'{save_init_folder}/handle_label/'):
        os.mkdir(rf'{save_init_folder}/handle_label/')
    if not os.path.exists(rf'{save_init_folder}/handle_label/{name}'):
        os.mkdir(rf'{save_init_folder}/handle_label/{name}')
    if not os.path.exists(rf'{save_init_folder}/{name}'):
        os.mkdir(rf'{save_init_folder}/{name}')
    if not os.path.exists(target_image_folder):
        os.mkdir(target_image_folder)
    if not os.path.exists(target_xml_folder):
        os.mkdir(target_xml_folder)
    image_extensions = ['.jpg', '.jpeg', '.png', '.PNG', '.JPG', '.JPEG']

    xml_files = [os.path.join(source_xml_folder, f) for f in os.listdir(source_xml_folder) if f.endswith('.xml')]

    selected_xmls = random.sample(xml_files, min(num_images * 3,len(xml_files)))  # 随机采样三倍数量

    copied_count = 0  # 用于记录实际复制的数量

    def copy_files(xml):
        nonlocal copied_count
        base_name = os.path.splitext(os.path.basename(xml))[0]
        for extension in image_extensions:
            source_img_file = os.path.join(source_image_folder, base_name + extension)
            target_image_file = os.path.join(target_image_folder, base_name + extension)
            if os.path.exists(source_img_file) and not os.path.exists(target_image_file):
                print(base_name)
                shutil.copy(source_img_file, target_image_folder)
                shutil.copy(xml, target_xml_folder)
                copied_count += 1
                if copied_count >= num_images:  # 判断是否达到设定数量
                    return True
        return False

    if len(categories)>0:  # 如果 categories 有值
        for xml in selected_xmls:
            tree = ET.parse(xml)
            root = tree.getroot()
            has_category = False
            for obj in root.findall('object'):
                name_elem = obj.find('name')
                if name_elem.text in categories:
                    has_category = True
                    break
            if has_category and copy_files(xml):
                break
    else:  # 如果 categories 为空，直接随机复制
        for xml in selected_xmls:
            if copy_files(xml):
                break

    print(f'{num_images} images and corresponding XML files have been copied to {target_image_folder}')



if __name__ == '__main__':
    source_init_folder = '/mnt/nfs_105/dataset_new'
    save_init_folder = '/mnt/nfs_105/dataset_small_20240716'
    name = 'visDrone'
    num_images = 1000
    # categories = ['safebelt']
    # categories = ['wire','nowire']
    categories = ['head']
    categories = []
    copy_random_images_and_xmls_with_condition(source_init_folder, save_init_folder, name, num_images,categories)