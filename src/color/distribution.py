import os
from pathlib import Path
import cv2
import numpy as np
import matplotlib.pyplot as plt

# 目标图片目录和输出目录
image_dir = Path('/home/work/liwenkai/sc_make_data/zengceng_helmet/object')
out_dir = Path('/home/work/liwenkai/sc_make_data/zengceng_helmet/distribution')
out_dir.mkdir(parents=True, exist_ok=True)

def get_image_paths(image_dir):
    return sorted([p for p in image_dir.iterdir() if p.suffix.lower() == '.jpg'])

def collect_rgb_hsv(image_paths):
    all_rgb = []
    all_hsv = []
    for img_path in image_paths:
        img = cv2.imread(str(img_path))
        if img is None:
            continue
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img_hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        all_rgb.append(img_rgb.reshape(-1, 3))
        all_hsv.append(img_hsv.reshape(-1, 3))
    if not all_rgb:
        raise RuntimeError('No images found or failed to load images.')
    all_rgb = np.concatenate(all_rgb, axis=0)
    all_hsv = np.concatenate(all_hsv, axis=0)
    return all_rgb, all_hsv

def plot_and_save_prob_bar(data, channel_names, colors, prefix, out_dir):
    channel_ranges = {
        'R': (0, 255), 'G': (0, 255), 'B': (0, 255),
        'H': (0, 179), 'S': (0, 255), 'V': (0, 255)
    }
    channel_bins = {
        'R': 256, 'G': 256, 'B': 256,
        'H': 180, 'S': 256, 'V': 256
    }
    for i, (ch, color) in enumerate(zip(channel_names, colors)):
        plt.figure(figsize=(6, 4))
        bins = channel_bins[ch]
        range_min, range_max = channel_ranges[ch]
        hist, bin_edges = np.histogram(data[:, i], bins=bins, range=(range_min, range_max), density=True)
        bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
        plt.bar(bin_centers, hist, width=(bin_edges[1] - bin_edges[0]), color=color, alpha=0.7, align='center')
        plt.title(f'{prefix} {ch} Distribution')
        plt.xlabel(f'{ch} value')
        plt.ylabel('Probability')
        plt.grid(True)
        plt.tight_layout()
        out_path = out_dir / f'{prefix.lower()}_{ch.lower()}_prob_bar.png'
        plt.savefig(str(out_path))
        plt.close()

def main():
    image_paths = get_image_paths(image_dir)
    all_rgb, all_hsv = collect_rgb_hsv(image_paths)
    # 保存RGB概率分布柱状图
    plot_and_save_prob_bar(all_rgb, ['R', 'G', 'B'], ['r', 'g', 'b'], 'RGB', out_dir)
    # 保存HSV概率分布柱状图
    plot_and_save_prob_bar(all_hsv, ['H', 'S', 'V'], ['orange', 'purple', 'gray'], 'HSV', out_dir)
    print(f'Probability bar charts saved to {out_dir}')

if __name__ == '__main__':
    main()
