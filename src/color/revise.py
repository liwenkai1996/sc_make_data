import cv2
import numpy as np
from pathlib import Path

# 方案1：平移H分量
def shift_hue(img_bgr, h_range_src=(0, 35), h_range_dst=(100, 135)):
    img_hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(img_hsv)
    mask = (h >= h_range_src[0]) & (h <= h_range_src[1])
    shift = h_range_dst[0] - h_range_src[0]
    h_new = h.copy()
    h_new[mask] = np.clip(h[mask] + shift, h_range_dst[0], h_range_dst[1])
    img_hsv_shifted = cv2.merge([h_new, s, v])
    img_bgr_shifted = cv2.cvtColor(img_hsv_shifted, cv2.COLOR_HSV2BGR)
    return img_bgr_shifted

# 方案2：H在0-35区间的像素与白色做alpha插值，alpha=0.7

def to_lighten_by_hue(img_bgr, h_range=(0, 35), alpha=0.7):
    """
    将H在h_range区间的像素与白色做插值，alpha越大越偏白，alpha=0.7为较偏白。
    """
    img_hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    h = img_hsv[:, :, 0]
    mask = (h >= h_range[0]) & (h <= h_range[1])
    img_bgr_out = img_bgr.copy().astype(np.float32)
    for c in range(3):
        img_bgr_out[..., c][mask] = img_bgr_out[..., c][mask] * (1 - alpha) + 255 * alpha
    img_bgr_out = np.clip(img_bgr_out, 0, 255).astype(np.uint8)
    return img_bgr_out

# 方案3：H在0-35区间的像素S分量随机赋值到20-30之间

def to_desaturate_by_hue(img_bgr, h_range=(0, 35), s_low=20, s_high=30):
    """
    将H在h_range区间的像素的S分量随机赋值到[s_low, s_high]之间，H和V保持不变。
    """
    img_hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(img_hsv)
    mask = (h >= h_range[0]) & (h <= h_range[1])
    s_new = s.copy()
    random_s = np.random.randint(s_low, s_high + 1, size=s.shape, dtype=s.dtype)
    s_new[mask] = random_s[mask]
    img_hsv_out = cv2.merge([h, s_new, v])
    img_bgr_out = cv2.cvtColor(img_hsv_out, cv2.COLOR_HSV2BGR)
    return img_bgr_out

def process_images(input_dir, output_dir, mode='shift', max_images=100, **kwargs):
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    image_paths = sorted([p for p in input_dir.iterdir() if p.suffix.lower() == '.jpg'])[:max_images]
    for img_path in image_paths:
        img = cv2.imread(str(img_path))
        if img is None:
            print(f'Failed to load {img_path}')
            continue
        if mode == 'shift':
            img_out = shift_hue(img)
        elif mode == 'lighten_hue':
            img_out = to_lighten_by_hue(img, **kwargs)
        elif mode == 'desaturate_hue':
            img_out = to_desaturate_by_hue(img, **kwargs)
        else:
            raise ValueError('mode must be "shift", "lighten_hue", or "desaturate_hue"')
        out_path = output_dir / img_path.name
        cv2.imwrite(str(out_path), img_out)
        print(f'Saved: {out_path}')

if __name__ == '__main__':
    input_dir = '/home/work/liwenkai/sc_make_data/helmet/object'
    output_dir_shift = '/home/work/liwenkai/sc_make_data/helmet/revise_shift'
    output_dir_lighten = '/home/work/liwenkai/sc_make_data/helmet/revise_lighten_hue'
    output_dir_desaturate = '/home/work/liwenkai/sc_make_data/helmet/revise_desaturate_hue'
    # shift_hue 效果
    process_images(input_dir, output_dir_shift, mode='shift', max_images=100)
    # 偏白（H在0-35区间，alpha=0.7）
    process_images(input_dir, output_dir_lighten, mode='lighten_hue', max_images=100, h_range=(0, 35), alpha=0.7)
    # S分量随机赋值到20-30（H在0-35区间）
    process_images(input_dir, output_dir_desaturate, mode='desaturate_hue', max_images=100, h_range=(0, 35), s_low=20, s_high=30)
