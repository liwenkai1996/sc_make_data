import math
import numpy as np
import cv2

class ShootPosition:
    def __init__(self, *fix, drone_lat, drone_lng, rel_alt, yaw, pitch, img_w=3840, img_h=2160, foc_len=31.08, sensor_w=6.4, sensor_h=4.8, max_vis_dis=1000, digital_zoom_ratio=1) -> None:
        self.fix = True if len(fix)>0 else False

        if self.fix:
            fx, fy, cx, cy, k1, k2, p1, p2, k3 = fix

            self.cameraMatrix = np.array(
                [
                    [fx, 0, cx],
                    [0, fy, cy],
                    [0,  0,  1]
                ], 
                dtype=np.float32
            )

            self.distCoeffs = np.array([k1, k2, p1, p2, k3], dtype=np.float32)

            self.mapx, self.mapy = self.initialize_distortion_mapping(self.cameraMatrix, self.distCoeffs, (img_w, img_h))

        
        # 假设地球半径约为6371km
        self.EARTH_RADIUS = 6371000 #6378137 6371000
        
        self.drone_lat = drone_lat
        self.drone_lng = drone_lng
        self.rel_alt = rel_alt
        self.max_vis_dis = max_vis_dis


        # 正北顺时针到正南是0-180度，正南顺时针到正北是-180-0度
        self.yaw_rad = math.radians(yaw)
        
        # 传入俯仰角0度是水平，-90度是向下垂直
        assert pitch <= 0
        self.pitch_rad = math.radians(90+pitch) 

        self.img_w = img_w
        self.img_h = img_h
        self.img_center_x, self.img_center_y = self.img_w/2, self.img_h/2


        self.fov_v = 2 * math.atan(sensor_h/(2*foc_len) / digital_zoom_ratio)
        self.fov_h = 2 * math.atan(sensor_w/(2*foc_len) / digital_zoom_ratio)

        # 以俯仰角作为中心点计算依据，计算中心坐标
        self.center_x, self.center_y, self.center_dis = self.get_center_position()
        # 入镜影像呈等腰梯形，计算中心宽度、高度、底边、顶边
        # 改动 20240820
        compare_h_low, compare_h_high, compare_w_low, compare_w_high = self.get_center_cross()
        # 图片中心为坐标原点
        self.pts_src = np.array([
            [-self.img_w/2, self.img_h/2], 
            [self.img_w/2, self.img_h/2], 
            [self.img_w/2, -self.img_h/2], 
            [-self.img_w/2, -self.img_h/2]
        ])
        # 地面梯形四角的实际坐标
        self.pts_dst = np.array([
            [-compare_w_high, compare_h_high], 
            [compare_w_high, compare_h_high], 
            [compare_w_low, -compare_h_low], 
            [-compare_w_low, -compare_h_low]
        ])
        
        self.transform_matrix = self.calculate_perspective_transform_matrix(self.pts_src, self.pts_dst)
        self.transform_matrix_inv = np.linalg.inv(self.transform_matrix)
    
    def correct_distortion(self, pixel_coords):
        
        # 确保数据类型为 np.float32
        pixel_coords = pixel_coords.astype(np.float32)
        # 确保数组是连续存储的
        pixel_coords = np.ascontiguousarray(pixel_coords)
        
        
        # 将像素坐标重构为 (N, 1, 2) 形式
        pixel_coords = pixel_coords.reshape(-1, 1, 2)
        # 矫正畸变
        undistorted_coords = cv2.undistortPoints(pixel_coords, self.cameraMatrix, self.distCoeffs, P=self.cameraMatrix)
        # 转换回 (x, y) 形式
        return undistorted_coords.reshape(-1, 2)
    
    def reverse_distortion_correction(self, point, mapx, mapy):
        # 取得畸变校正后的点的最近整数坐标
        px, py = int(round(point[0])), int(round(point[1]))
        # 确保坐标在有效范围内
        if 0 <= px < mapx.shape[1] and 0 <= py < mapy.shape[0]:
            # 获取畸变前的坐标
            original_x, original_y = mapx[py, px], mapy[py, px]
            return original_x, original_y
        return None

    
    def initialize_distortion_mapping(self, cameraMatrix, distCoeffs, imageSize):
        mapx, mapy = cv2.initUndistortRectifyMap(cameraMatrix, distCoeffs, None, cameraMatrix, imageSize, cv2.CV_32FC1)
        return mapx, mapy


    @staticmethod
    def rotate_and_translate_clockwise(x, y, a, m, n):
        # 顺时针旋转矩阵
        R_clockwise = np.array([[np.cos(a), np.sin(a)],
                                [-np.sin(a),  np.cos(a)]])
        
        # 初始坐标
        initial_point = np.array([x, y])
        
        # 旋转
        rotated_point = R_clockwise.dot(initial_point)
        
        # 平移
        final_point = rotated_point + np.array([m, n])
        
        return final_point
    
    @staticmethod
    def rotate_and_translate_counter_clockwise(x, y, a, m, n):
        # 逆向平移
        translated_x = x - m
        translated_y = y - n
        
        # 逆时针旋转矩阵
        R_counter_clockwise = np.array([[np.cos(a), -np.sin(a)],
                                        [np.sin(a),  np.cos(a)]])
        
        # 应用逆时针旋转
        final_point = R_counter_clockwise.dot(np.array([translated_x, translated_y]))
        
        return final_point[0], final_point[1]

    
    @staticmethod
    def calculate_perspective_transform_matrix(pts_src, pts_dst):
        """计算透视变换矩阵"""
        matrix = cv2.getPerspectiveTransform(pts_src.astype(np.float32), pts_dst.astype(np.float32))
        return matrix

    @staticmethod
    def map_image_to_ground(pixel_coord, transform_matrix):
        """映射像素坐标到地面坐标"""
        # 添加齐次坐标
        pixel_coord_homogeneous = np.array([pixel_coord[0], pixel_coord[1], 1]).reshape(-1, 1)
        ground_coord = np.dot(transform_matrix, pixel_coord_homogeneous)
        ground_coord = ground_coord / ground_coord[2]  # 转换回非齐次坐标
        return ground_coord[0:2].flatten()
    

    
    def get_center_position(self):
        # 根据相对高度、俯仰角、偏航角确定照片中心点相对世界坐标
        if math.isclose(self.pitch_rad, math.pi / 2, rel_tol=1e-5):
            return 0, 0, float('inf')  # 当俯仰角接近90度时返回无穷远
        distance = self.rel_alt * math.tan(self.pitch_rad)

        x = distance * math.sin(self.yaw_rad)
        y = distance * math.cos(self.yaw_rad)

        return x, y, distance
    
    # # 计算投影面宽度
    # def get_rel_width(self, theta):
    #     if math.isclose(theta, math.pi/2, rel_tol=1e-5):
    #         w = self.max_vis_dis * math.tan(self.fov_h/2)
    #     else:
    #         oc = self.rel_alt / math.cos(theta) # 侧面视角，相机到地面中心的距离
    #         w = oc * math.tan(self.fov_h/2)     
    #     return w   
    
    

    # def get_center_cross(self):
    #     # 以视场角划分的可见区域内，中心点十字线段长度
    #     w = self.get_rel_width(self.pitch_rad)

    #     theta_low = self.pitch_rad - self.fov_v / 2
    #     w_low = self.get_rel_width(theta_low)
        
    #     theta_high = self.pitch_rad + self.fov_v / 2
    #     w_high = self.get_rel_width(theta_high)

    #     dis_low = self.rel_alt * math.tan(theta_low)
    #     h_low = self.center_dis - dis_low
    #     h_high = self.rel_alt * math.tan(theta_high) - self.center_dis
    #     return w, h_low, h_high, w_low, w_high

# 改动 20240820
    def get_center_cross(self):
        # 先根据fov_v计算ol
        ol_theta = self.pitch_rad + self.fov_v/2
        ol = self.rel_alt / math.cos(ol_theta)
        # 再计算真实投射高度H
        H = math.cos(self.fov_v/2) * ol
        # 根据fov_h及H计算真实投射矩形宽,矩形宽即为截面投射梯形顶边w_high
        w_high = math.tan(self.fov_h/2) * H       #这里为什么乘H

        # 计算侧视图底边长度h_low, h_high, 并 根据fov_v计算ow
        h_low, h_high, ow = 0, 0, 0
        if self.pitch_rad > self.fov_v/2:
            ow_theta = self.pitch_rad-self.fov_v/2
            h_low = self.center_dis - self.rel_alt * math.tan(ow_theta)
            h_high = self.rel_alt * math.tan(ol_theta) - self.center_dis
            ow = self.rel_alt / math.cos(ow_theta)
        elif self.pitch_rad < self.fov_v/2:
            ow_theta = self.fov_v/2 - self.pitch_rad
            h_low = self.center_dis + self.rel_alt * math.tan(ow_theta)
            h_high = self.rel_alt * math.tan(ol_theta) - self.center_dis
            ow = self.rel_alt / math.cos(ow_theta)
        else:
            h_low = self.rel_alt * math.tan(self.fov_v/2)
            h_high = self.rel_alt * math.tan(ol_theta) - h_low
            ow = self.rel_alt

        # 根据等比三角形，可以得到w_low,即截面投射梯形底边
        w_low = w_high / ol * ow

        return h_low, h_high, w_low, w_high

    def get_rel_position(self, pix_x, pix_y):
        img_off_x = pix_x - self.img_center_x
        img_off_y = self.img_center_y-pix_y

        pixel_coord = np.array([img_off_x, img_off_y])
        # 映射到地面坐标
        ground_coord = self.map_image_to_ground(pixel_coord, self.transform_matrix)
        # 旋转并平移坐标，偏航角已是顺时针，故不需反转
        rel_x, rel_y = self.rotate_and_translate_clockwise(
            ground_coord[0], ground_coord[1], self.yaw_rad, self.center_x, self.center_y)
        # print(f'check b in = {ground_coord[0], ground_coord[1]}, out = {rel_x, rel_y}')
        # print(f'check c in = {pix_x, pix_y}, out = {rel_x, rel_y}')
        return rel_x, rel_y

    def get_rel_geo(self, pix_x, pix_y):
        if self.fix:
            # 应用畸变校正
            corrected_pix = self.correct_distortion(np.array([[pix_x, pix_y]]))
            pix_x, pix_y = corrected_pix[0, 0], corrected_pix[0, 1]

        # 将偏移量转换为经纬度变化
        rel_x, rel_y = self.get_rel_position(pix_x, pix_y)
        # print(fr'rel_x, rel_y = {rel_x, rel_y}' )

        delta_lat = (rel_y / self.EARTH_RADIUS) * (180 / math.pi)
        delta_lng = (rel_x / (self.EARTH_RADIUS * math.cos(math.radians(self.drone_lat)))) * (180 / math.pi)

        # print(f'check a in = {rel_x, rel_y}, out = {self.drone_lng+delta_lng, self.drone_lat+delta_lat}')
        return self.drone_lng+delta_lng, self.drone_lat+delta_lat
    
    ###########################################

    def get_rel_position_rev(self, rel_x, rel_y):
        ground_coord_x, ground_coord_y = self.rotate_and_translate_counter_clockwise(rel_x, rel_y, self.yaw_rad, self.center_x, self.center_y)
        # print(f'check b` in = {rel_x, rel_y}, out = {ground_coord_x, ground_coord_y}')

        ground_coord = np.array([ground_coord_x, ground_coord_y])
        pixel_coord = self.map_image_to_ground(ground_coord, self.transform_matrix_inv)

        img_off_x, img_off_y = pixel_coord[0], pixel_coord[1]
        pix_x = img_off_x + self.img_center_x
        pix_y = self.img_center_y - img_off_y
        # print(f'check c` in = {rel_x, rel_y}, out = {pix_x, pix_y}')
        return pix_x, pix_y

    def get_rel_geo_rev(self, lon, lat):
        delta_lng = lon - self.drone_lng
        delta_lat = lat - self.drone_lat
        
        rel_y = delta_lat * self.EARTH_RADIUS / 180 * math.pi  + 0.08* math.cos(self.yaw_rad)   #增加相机和定位的差异
        rel_x = delta_lng * self.EARTH_RADIUS / 180 * math.pi * math.cos(math.radians(self.drone_lat)) +0.08* math.sin(self.yaw_rad)

        # print(f'check a` in = {lon, lat}, out = {rel_x, rel_y}')
        pix_x, pix_y = self.get_rel_position_rev(rel_x, rel_y)

        if self.fix:
            original_coords = self.reverse_distortion_correction((pix_x, pix_y), self.mapx, self.mapy)
            if original_coords is not None:
                pix_x, pix_y = original_coords

        # 超出边界
        pix_x = min(max(0, pix_x), self.img_w)
        pix_y = min(max(0, pix_y), self.img_h)
        return pix_x, pix_y

    def get_image_coord(self, lon, lat):
        return self.get_rel_geo_rev(lon, lat)

    
if __name__ == '__main__':
    from cal_dis import *
    # 设置和之前一样的参数
    t = ShootPosition(
        drone_lat=24.412595044,
        drone_lng=118.026013848,
        rel_alt=38.581,
        yaw=114.7,
        pitch=-89.7,
        img_w=4032, 
        img_h=3024, 
        foc_len=6.72, 
        sensor_w=9.69, 
        sensor_h=7.27
    )

    # 机场像素坐标    
    test_pix_x,  test_pix_y = 2500, 780
    # 机场经纬度坐标
    test_lon, test_lat = 118.026079442, 24.412509711

    # 像素转坐标测试
    lon, lat = t.get_rel_geo(test_pix_x, test_pix_y)
    distance = haversine_distance(lat, lon, test_lat, test_lon)
    print(f'像素转坐标 差距{distance}米')

    # 坐标转像素测试
    pix_x, pix_y = t.get_image_coord(test_lon, test_lat)
    print(pix_x, pix_y )
    pix_distance = calculate_pixel_distance(pix_x, pix_y, test_pix_x, test_pix_y)
    print(f'坐标转像素 差距{pix_distance}像素')


