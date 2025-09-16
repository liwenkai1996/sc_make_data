import os
def make_dir(folder):
    if not os.path.exists(folder):
        os.mkdir(folder)
        
def get_folder_list(folder):
    return [f for f in os.listdir(folder) if os.path.isdir(os.path.join(folder, f))]