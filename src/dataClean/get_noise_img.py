import cv2
import numpy as np
import random
from scipy import signal

# JPEG Loss Function
def add_jpeg_loss(img, min_quality=30, max_quality=35):
    """Apply JPEG compression loss with a random quality within a defined range."""
    quality = random.randint(min_quality, max_quality)  # Random quality between min and max
    encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), quality]
    _, encoded_img = cv2.imencode('.jpeg', img, encode_param)
    img_jpeg_loss = cv2.imdecode(encoded_img, cv2.IMREAD_COLOR)

    height, width = img_jpeg_loss.shape[:2]
    # 计算缩放后的宽度和高度，这里都变为原来的0.5倍
    new_width = int(width * 0.5)
    new_height = int(height * 0.5)

    # 缩放图像
    img_jpeg_resize = cv2.resize(img_jpeg_loss, (new_width, new_height), interpolation=cv2.INTER_AREA)

    return img_jpeg_resize


# Mean Filter
def mean_filter(img, kernel_size=5):
    """Apply mean filter (box filter)."""
    img_first = cv2.blur(img, (kernel_size, kernel_size))
    img_second = cv2.blur(img_first, (kernel_size, kernel_size))

    return img_second


# Gaussian Filter
def gaussian_filter(img, kernel_size=11, sigma=0):
    """Apply Gaussian filter."""
    img_first = cv2.GaussianBlur(img, (5, 5), sigma)
    img_second = cv2.GaussianBlur(img_first, (kernel_size, kernel_size), sigma)
    return img_second


# Add Gaussian noise
def add_gaussian_noise(img, mean=0, sigma=25):
    """Add Gaussian noise to the image."""
    row, col, ch = img.shape
    gauss = np.random.normal(mean, sigma, (row, col, ch))  # Generate Gaussian noise
    noisy_img = np.uint8(np.clip(img + gauss, 0, 255))  # Add noise and ensure pixel values stay within [0, 255]
    return noisy_img


# Add Salt and Pepper noise
def add_salt_and_pepper_noise(img, salt_prob=0.01, pepper_prob=0.01):
    """Add salt and pepper noise to the image."""
    row, col, ch = img.shape
    noisy_img = np.copy(img)

    # Salt noise (set random pixels to 255)
    salt = np.random.random((row, col, ch)) < salt_prob
    noisy_img[salt] = 255

    # Pepper noise (set random pixels to 0)
    pepper = np.random.random((row, col, ch)) < pepper_prob
    noisy_img[pepper] = 0

    return noisy_img


# 调整颜色饱和度
def adjust_color_saturation(img, saturation_factor=0.5):
    """Adjust the color saturation of the image."""
    hsv_image = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hsv_image[:, :, 1] = hsv_image[:, :, 1] * saturation_factor
    return cv2.cvtColor(hsv_image, cv2.COLOR_HSV2BGR)


# 添加模糊效果（除了已有的高斯模糊、均值模糊，这里添加中值模糊示例）
def median_blur(img, kernel_size=5):
    """Apply median blur to the image."""
    return cv2.medianBlur(img, kernel_size)


# 添加马赛克效果
# def add_mosaic(img, block_size=10):
#     """Add mosaic effect to the image."""
#     height, width = img.shape[:2]
#     for y in range(0, height, block_size):
#         for x in range(0, width, block_size):
#             roi = img[y:y + block_size, x:x + block_size]
#             if roi.size > 0:
#                 # 取区域内的平均值来替代该区域像素值，实现马赛克效果
#                 avg_color = np.mean(roi, axis=(0, 1)).astype(np.uint8)
#                 img[y:y + block_size, x:x + block_size] = np.full(roi.shape, avg_color, dtype=np.uint8)
#     return img

def add_mosaic(img, base_block_size=3, min_block_size=2, max_block_size=5):
    """
    Add mosaic effect to the image with adaptive block sizes within a specified range.

    :param img: Input image.
    :param base_block_size: The initial or reference block size.
    :param min_block_size: The minimum allowed block size.
    :param max_block_size: The maximum allowed block size.
    :return: Image with mosaic effect applied.
    """
    height, width = img.shape[:2]
    # 用于存储不同区域对应的块大小的二维数组，初始化为base_block_size
    block_sizes = np.full((height // base_block_size, width // base_block_size), base_block_size, dtype=np.int32)

    # 根据一定规则调整不同区域的块大小（这里简单示例按照从图像中心到边缘逐渐变小的规则）
    center_y, center_x = height // 2, width // 2
    for y in range(block_sizes.shape[0]):
        for x in range(block_sizes.shape[1]):
            dist_to_center = np.sqrt((y * base_block_size - center_y) ** 2 + (x * base_block_size - center_x) ** 2)
            relative_size = 1 - dist_to_center / np.sqrt((height / 2) ** 2 + (width / 2) ** 2)
            adjusted_size = int(base_block_size * (1 + relative_size * (max_block_size - base_block_size) / base_block_size))
            block_sizes[y, x] = max(min_block_size, min(adjusted_size, max_block_size))

    mosaic_img = np.copy(img)
    for y in range(block_sizes.shape[0]):
        for x in range(block_sizes.shape[1]):
            block_size = block_sizes[y, x]
            start_y = y * base_block_size
            end_y = min((y + 1) * base_block_size, height)
            start_x = x * base_block_size
            end_x = min((x + 1) * base_block_size, width)
            roi = mosaic_img[start_y:end_y, start_x:end_x]
            if roi.size > 0:
                avg_color = np.mean(roi, axis=(0, 1)).astype(np.uint8)
                mosaic_img[start_y:end_y, start_x:end_x] = np.full(roi.shape, avg_color, dtype=np.uint8)
    return mosaic_img

def apply_jpeg_and_filter(img, min_quality=30, max_quality=35, filter_type=None, noise_type=None,
                          saturation_factor=None, blur_type=None, mosaic_size=None):
    """Apply JPEG compression loss, noise, a filter (mean, gaussian, butterworth),
    and other additional effects like color saturation adjustment, blur, and mosaic."""
    img_jpeg = add_jpeg_loss(img, min_quality, max_quality)

    # Add noise if specified
    if noise_type == 'gaussian':
        img_jpeg = add_gaussian_noise(img_jpeg)
    elif noise_type == 'salt_and_pepper':
        img_jpeg = add_salt_and_pepper_noise(img_jpeg)

    # Apply filter if specified
    if filter_type == 'mean':
        img_jpeg = mean_filter(img_jpeg)
    elif filter_type == 'gaussian':
        img_jpeg = gaussian_filter(img_jpeg)
    elif filter_type == 'median':
        img_jpeg = median_blur(img_jpeg)

    # Adjust color saturation if specified
    if saturation_factor is not None:
        img_jpeg = adjust_color_saturation(img_jpeg, saturation_factor)

    # Apply additional blur if specified
    if blur_type == 'median':
        img_jpeg = median_blur(img_jpeg)

    # Add mosaic effect if specified
    if mosaic_size is not None:
        # img_jpeg = add_mosaic(img_jpeg, mosaic_size)
        img_jpeg = add_mosaic(img_jpeg)

    return img_jpeg


# Example usage
if __name__ == "__main__":
    # Load an image
    filter_key = 'gaussian'
    # filter_key = 'mean'
    # filter_key = 'butterworth'
    # filter_key = 'median'

    # noise_key = 'gaussian'
    noise_key = 'salt_and_pepper'
    noise_key = None

    saturation_factor = 0.8
    blur_type = None
    mosaic_size = 2

    img = cv2.imread('/home/work/liwenkai/smart_construction/testImg/testImgs17/DJI_20241211150322_0001_V_预制区=1号.jpeg')

    # Apply JPEG compression and then a random filter and other effects
    img_filtered = apply_jpeg_and_filter(img, min_quality=30, max_quality=35, filter_type=filter_key,
                                         noise_type=noise_key, saturation_factor=saturation_factor,
                                         blur_type=blur_type, mosaic_size=mosaic_size)
    cv2.imwrite(rf'/home/work/liwenkai/sc_make_data/src/dataClean/images/new_images_{filter_key}_{noise_key}_{saturation_factor}_{blur_type}_{mosaic_size}.jpeg',
                img_filtered)