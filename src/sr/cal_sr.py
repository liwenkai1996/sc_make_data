import re
import pickle

def save_data(data):
    with open('data.pkl', 'wb') as f:
        pickle.dump(data, f)



def parse_and_analyze_log(log_file_path):
    data = []
    i = 0
    with open(log_file_path, 'r') as file:
        log_content = file.read()
        for line in log_content.split('\n'):
            i+=1
            if(i==999):
                print(i)
            if line.startswith('2024-07-11') or line.startswith('2024-07-12') or line.startswith('2024-07-13') or line.startswith('2024-07-14') or line.startswith('2024-07-15'):
                match = re.search(r'epoch:\s*(\d+),\s*iter:\s*([\d,]+),\s*lr:\(([\d.e+-]+),\)', line)
                if match:
                    epoch = int(match.group(1))
                    cur_iter = int(match.group(2).replace(',', ''))
                    lr = float(match.group(3))
                    match_pix = re.search(r'l_g_pix:\s*([\d.e+-]+)', line)
                    match_percep = re.search(r'l_g_percep:\s*([\d.e+-]+)', line)
                    match_gan = re.search(r'l_g_gan:\s*([\d.e+-]+)', line)
                    match_d_real = re.search(r'l_d_real:\s*([\d.e+-]+)', line)
                    match_out_d_real = re.search(r'out_d_real:\s*([\d.e+-]+)', line)
                    match_d_fake = re.search(r'l_d_fake:\s*([\d.e+-]+)', line)
                    match_out_d_fake = re.search(r'out_d_fake:\s*([\d.e+-]+)', line)
                    if match_pix and match_percep and match_gan and match_d_real and match_out_d_real and match_d_fake and match_out_d_fake:
                        l_g_pix = float(match_pix.group(1))
                        l_g_percep = float(match_percep.group(1))
                        l_g_gan = float(match_gan.group(1))
                        l_d_real = float(match_d_real.group(1))
                        out_d_real = float(match_out_d_real.group(1))
                        l_d_fake = float(match_d_fake.group(1))
                        out_d_fake = float(match_out_d_fake.group(1))
                        data.append({
                            'epoch': epoch,
                            'iter': cur_iter,
                            'lr': lr,
                            'l_g_pix': l_g_pix,
                            'l_g_percep': l_g_percep,
                            'l_g_gan': l_g_gan,
                            'l_d_real': l_d_real,
                            'out_d_real': out_d_real,
                            'l_d_fake': l_d_fake,
                            'out_d_fake': out_d_fake
                        })
        return data

def read_data():
    with open('data.pkl', 'rb') as f:
        data = pickle.load(f)
    return data

log_file_path = './test/sr/200_train_debug_sc_realesrgan_train_20240712_180352.log'
data = parse_and_analyze_log(log_file_path)
save_data(data)

data = read_data()
print(len(data))

