
# 安装 SSH 服务
RUN apt-get update && apt-get install -y openssh-server
RUN mkdir /var/run/sshd

# 设置 root 用户密码
RUN echo 'root:liling' | chpasswd

# 允许 root 用户通过 SSH 登录
RUN sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config

# SSH 登录时禁用 DNS 查询以加快登录速度
RUN sed -i 's/#UseDNS yes/UseDNS no/' /etc/ssh/sshd_config

# 暴露 SSH 端口
EXPOSE 22

# 启动 SSH 服务
CMD ["/usr/sbin/sshd", "-D"]



# docker run --gpus all -it --name sc -v /home/liling/:/workspace 639acf27b78e bash
# conda create -n yolov11 python=3.10
# conda init bash
# source ~/.bashrc
# conda activate yolov11
# pip install ultralytics==8.3.22 -i https://mirrors.aliyun.com/pypi/simple/
# pip install torch==2.3.0 -i https://mirrors.aliyun.com/pypi/simple/
# pip install torchvision==0.18.0 -i https://mirrors.aliyun.com/pypi/simple/
# pip install PyWavelets==1.8.0 -i https://mirrors.aliyun.com/pypi/simple/
# sudo apt-get update
# apt-get install -y libgl1-mesa-glx