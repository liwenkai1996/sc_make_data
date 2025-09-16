import numpy as np
import matplotlib.pyplot as plt

def obb_to_rect_pca(obb_points):
    """使用PCA方法将OBB转换为轴对齐矩形"""
    points = np.array(obb_points, dtype=np.float32)
    
    # 计算中心点
    center = np.mean(points, axis=0)
    
    # 去中心化
    centered_points = points - center
    
    # 计算协方差矩阵
    cov_matrix = np.cov(centered_points, rowvar=False)
    
    # 计算特征值和特征向量
    eigenvalues, eigenvectors = np.linalg.eigh(cov_matrix)
    
    # 获取主方向
    major_direction = eigenvectors[:, np.argmax(eigenvalues)]
    
    # 计算旋转角度
    angle = np.arctan2(major_direction[1], major_direction[0])
    
    # 旋转点到主方向坐标系
    rotation_matrix = np.array([
        [np.cos(-angle), -np.sin(-angle)],
        [np.sin(-angle), np.cos(-angle)]
    ])
    rotated_points = np.dot(centered_points, rotation_matrix)
    
    # 计算边界
    min_coords = np.min(rotated_points, axis=0)
    max_coords = np.max(rotated_points, axis=0)
    
    # 构建矩形
    x_min, y_min = min_coords
    x_max, y_max = max_coords
    rotated_rect_points = np.array([
        [x_min, y_min],
        [x_max, y_min],
        [x_max, y_max],
        [x_min, y_max]
    ])
    
    # 旋转回原坐标系
    inverse_rotation_matrix = np.array([
        [np.cos(angle), -np.sin(angle)],
        [np.sin(angle), np.cos(angle)]
    ])
    original_rect_points = np.dot(rotated_rect_points, inverse_rotation_matrix) + center
    
    # 确保顶点按逆时针顺序排列
    centroid = np.mean(original_rect_points, axis=0)
    angles = np.arctan2(original_rect_points[:,1] - centroid[1], 
                       original_rect_points[:,0] - centroid[0])
    sorted_indices = np.argsort(angles)
    sorted_points = original_rect_points[sorted_indices].tolist()
    
    return sorted_points

def obb_to_rect_simple(obb_points):
    """直接计算轴对齐边界框（不考虑方向）"""
    points = np.array(obb_points)
    x_coords = points[:, 0]
    y_coords = points[:, 1]
    
    min_x, max_x = np.min(x_coords), np.max(x_coords)
    min_y, max_y = np.min(y_coords), np.max(y_coords)
    
    return [
        (min_x, min_y),  # 左下角
        (max_x, min_y),  # 右下角
        (max_x, max_y),  # 右上角
        (min_x, max_y),  # 左上角
    ]

def calculate_width_height(points):
    """计算矩形的宽和高"""
    p0, p1, p2, p3 = points
    width = np.sqrt((p1[0] - p0[0])**2 + (p1[1] - p0[1])**2)
    height = np.sqrt((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)
    return width, height

def plot_results(obb_points, rect_points_pca, rect_points_simple):
    """可视化OBB和两种矩形转换结果"""
    plt.figure(figsize=(12, 10))
    
    # 绘制OBB
    obb_x = [p[0] for p in obb_points] + [obb_points[0][0]]
    obb_y = [p[1] for p in obb_points] + [obb_points[0][1]]
    plt.plot(obb_x, obb_y, 'r-', linewidth=2, label='OBB')
    
    # 绘制PCA方法得到的矩形
    rect_pca_x = [p[0] for p in rect_points_pca] + [rect_points_pca[0][0]]
    rect_pca_y = [p[1] for p in rect_points_pca] + [rect_points_pca[0][1]]
    plt.plot(rect_pca_x, rect_pca_y, 'g--', linewidth=2, label='PCA方法')
    
    # 绘制简单轴对齐矩形
    rect_simple_x = [p[0] for p in rect_points_simple] + [rect_points_simple[0][0]]
    rect_simple_y = [p[1] for p in rect_points_simple] + [rect_points_simple[0][1]]
    plt.plot(rect_simple_x, rect_simple_y, 'b-.', linewidth=2, label='简单轴对齐')
    
    # 标记顶点
    for i, p in enumerate(obb_points):
        plt.annotate(f'OBB-{i+1}', (p[0]+2, p[1]+2), fontsize=9)
    
    for i, p in enumerate(rect_points_pca):
        plt.annotate(f'PCA-{i+1}', (p[0]+2, p[1]+2), fontsize=9, color='green')
    
    for i, p in enumerate(rect_points_simple):
        plt.annotate(f'Simple-{i+1}', (p[0]+2, p[1]+2), fontsize=9, color='blue')
    
    plt.title('OBB到轴对齐矩形的转换')
    plt.legend()
    plt.axis('equal')
    plt.grid(True)
    plt.show()

# 使用您提供的坐标
obb_points = [(568, 407), (680, 485), (654, 521), (542, 443)]

# 计算两种矩形转换结果
rect_points_pca = obb_to_rect_pca(obb_points)
rect_points_simple = obb_to_rect_simple(obb_points)

# 计算并打印宽高
obb_width, obb_height = calculate_width_height(obb_points)
pca_width, pca_height = calculate_width_height(rect_points_pca)
simple_width, simple_height = calculate_width_height(rect_points_simple)

# 计算面积
obb_area = obb_width * obb_height
pca_area = pca_width * pca_height
simple_area = simple_width * simple_height

print("===== 原始OBB =====")
print(f"坐标: {obb_points}")
print(f"宽={obb_width:.2f}, 高={obb_height:.2f}, 面积={obb_area:.2f}")

print("\n===== PCA方法转换结果 =====")
print(f"坐标: {rect_points_pca}")
print(f"宽={pca_width:.2f}, 高={pca_height:.2f}, 面积={pca_area:.2f}")

print("\n===== 简单轴对齐方法转换结果 =====")
print(f"坐标: {rect_points_simple}")
print(f"宽={simple_width:.2f}, 高={simple_height:.2f}, 面积={simple_area:.2f}")

# 可视化结果
# plot_results(obb_points, rect_points_pca, rect_points_simple)