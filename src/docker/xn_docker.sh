'''欣诺服务器docker配置'''
# 安装 SSH 服务
# apt-get update && apt-get install -y openssh-server
# mkdir /var/run/sshd

# # 设置 root 用户密码
# echo 'root:liling' | chpasswd

# # 允许 root 用户通过 SSH 登录
# sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config

# # SSH 登录时禁用 DNS 查询以加快登录速度
# sed -i 's/#UseDNS yes/UseDNS no/' /etc/ssh/sshd_config
# sed -i '/^Port/ d' /etc/ssh/sshd_config  # 先删除已有Port配置
# echo "Port 12222" >> /etc/ssh/sshd_config  # 添加新端口
# mkdir -p /root/.ssh
# chmod 700 /root/.ssh
# 粘贴200的authorized_keys到/root/.ssh路径下
# 重启ssh
# service ssh restart


'''配置docker'''
# vit
# docker run -d -p 7815:22 --shm-size=32g --gpus all -it --name sc_vit -v /home/:/workspace 9aee7284842f bash

# docker run -d -p 2222:22 --shm-size=32g --gpus all -it --name sc -v /home/:/workspace 6cd8ee785bda bash
# conda create -n yolov11 python=3.10
# conda init bash
# source ~/.bashrc
# conda activate yolov11
# pip install ultralytics==8.3.22 -i https://mirrors.aliyun.com/pypi/simple/
# pip install torch==2.3.0 -i https://mirrors.aliyun.com/pypi/simple/
# pip install torchvision==0.18.0 -i https://mirrors.aliyun.com/pypi/simple/
# pip install PyWavelets==1.8.0 -i https://mirrors.aliyun.com/pypi/simple/
# pip uninstall nvidia-cudnn-cu12
# sudo apt-get update
# apt-get install -y libgl1-mesa-glx