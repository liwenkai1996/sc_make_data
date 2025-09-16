from shootPosition import *
import numpy as np
import os 
from readImgInfo import get_exif, get_image_size, get_img_info
import math


def haversine(lon1, lat1, lon2, lat2):
    # 将角度转换为弧度
    lon1, lat1, lon2, lat2 = map(math.radians, [lon1, lat1, lon2, lat2])
    # Haversine 公式
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))

    # 地球半径，单位：千米
    R = 6371.0

    # 计算距离
    distance = R * c * 1000  # 转换为米
    return distance

def test1():
    root_path = r'/home/work/liwenkai/sc_make_data/src/calibration/test20250226/'

    lon_start,lat_start,gimbal_start =0,0,0 
    for gimbal in np.arange(-90,-88,0.1):
        for file in os.listdir(root_path):
            
            
            img_path = os.path.join(root_path, file)
            exif = get_exif(img_path)
            info = get_img_info(img_path)
            if(file!='org_1c4ec04954f5d2d8_1740540446000.jpg'):
                continue
            fix_info = lambda x: float(x[1:]) if x[0] == '+' else float(x)

            gimbal_yaw = fix_info(info['GimbalYawDegree'])  #偏航角
            rel_alt = fix_info(info['RelativeAltitude']) # RelativeAltitude AbsoluteAltitude
            drone_lat = fix_info(info['GpsLatitude'])
            drone_lng = fix_info(info['GpsLongitude'])
            digital_zoom_ratio = exif['DigitalZoomRatio']  #光学变焦1
            img_w = exif['ExifImageWidth']
            img_h = exif['ExifImageHeight']
            foc_len = exif['FocalLength']   #焦距
            sensor_w = 6.4 # 6.4 9.696 11.89 10.91
            sensor_h = 4.8 # 4.8 7.272 6.69 8.18
            cmos = '1/2英寸'
            gimbal_pitch = np.round(gimbal,1)
            # rel_alt =100
            t = ShootPosition(
                drone_lat=drone_lat,
                drone_lng=drone_lng,
                rel_alt=rel_alt,
                yaw=gimbal_yaw,
                pitch=gimbal_pitch,
                img_w=img_w, 
                img_h=img_h, 
                foc_len=foc_len, 
                sensor_w=sensor_w, 
                sensor_h=sensor_h,
                max_vis_dis=1000
            )

            test_points = [(img_w/2, img_h/2)]
            for point in test_points:
                lon, lat = t.get_rel_geo(point[0], point[1])
                if(gimbal==-90):
                    gimbal_start = gimbal
                    lon_start ,lat_start= lon,lat
                # print(point, lon, lat)
                dist = haversine(lon_start, lat_start, lon, lat)
                print(f"{gimbal_start}度经纬度和{gimbal_pitch} 经纬度之间的距离: {dist:.2f} 米")    
            
            
def test2():
    # 坐标转像素测试
    root_path = r'/home/work/liwenkai/sc_make_data/src/calibration/test/test20250318/'
    out_path = r'/home/work/liwenkai/sc_make_data/src/calibration/test/testout20250318_90'
    if not os.path.exists(out_path):
        os.mkdir(out_path)

    for file in os.listdir(root_path):
        print('============')
        
        img_path = os.path.join(root_path, file)
        exif = get_exif(img_path)
        info = get_img_info(img_path)
        # print(f"CameraSerialNumber={info['CameraSerialNumber']}, ImageSource={info['ImageSource']},FocalLength={exif['FocalLength']},FocalLengthIn35mmFilm={exif['FocalLengthIn35mmFilm']},DigitalZoomRatio={exif['DigitalZoomRatio']}")

        # print("="*10)
        # continue

        fix_info = lambda x: float(x[1:]) if x[0] == '+' else float(x)

        gimbal_yaw = fix_info(info['GimbalYawDegree'])
        gimbal_pitch = fix_info(info['GimbalPitchDegree'])
        rel_alt = fix_info(info['RelativeAltitude']) # RelativeAltitude AbsoluteAltitude
        drone_lat = fix_info(info['GpsLatitude'])
        drone_lng = fix_info(info['GpsLongitude'])
        
        # rel_alt = 89
        
        
        # if(int(gimbal_pitch)!=-90):
        #     continue
        print(gimbal_yaw,gimbal_pitch,rel_alt)
        # num = random.uniform(0, 100)
        # import random

        digital_zoom_ratio = exif['DigitalZoomRatio']
        img_w = exif['ExifImageWidth']
        img_h = exif['ExifImageHeight']
        foc_len = exif['FocalLength']
        print(file)
        # print(exif)
        # print(info)
        print(img_w, img_h, foc_len)
        print(drone_lng,drone_lat)
        sensor_w = 6.4 # 6.4 9.696 11.89 10.91
        sensor_h = 4.8 # 4.8 7.272 6.69 8.18
        cmos = '1/2英寸'

        if 'DewarpData' in info: # 畸变参数信息
            fix = info['DewarpData'].split(';')[-1].split(',')
            fix = tuple([float(x) for x in fix])
        else: # fx, fy, cx, cy, k1, k2, p1, p2, k3 
            fix = [
                2.143024611418874e+04,
                2.143254947466399e+04,
                2.166479661217936e+03,
                1.468680299827227e+03,
                -0.198679689576246,
                9.424367201888147,
                -7.571351484574881e-04,
                7.884795989846587e-04,
                -6.673050600745847e+02
            ]
        # fix = []    

        
        #四个点经纬度
        # fous_position = [
        #                 (114.1765548,30.6034194),
        #                 (114.1765663,30.6034521),
        #                 (114.176582,30.6034446),
        #                 (114.1765709,30.6034141),
        #                 ]
        fous_position = [
                        (114.1765559,30.6034223),
                        (114.1765675,30.6034547),
                        (114.1765820,30.6034488),
                        (114.1765715,30.6034188),
                    ]
        foucs_dist = []   

        for i in range(len(fous_position)):
            lon, lat = fous_position[i]
            foucs_dist.append(haversine(lon, lat, drone_lng, drone_lat))
        
        focus_ind = foucs_dist.index(min(foucs_dist))+1
        print(foucs_dist,focus_ind)


        t = ShootPosition(
            *fix,
            drone_lat=drone_lat,
            drone_lng=drone_lng,
            rel_alt=rel_alt,
            yaw=gimbal_yaw,
            pitch=gimbal_pitch,
            img_w=img_w, 
            img_h=img_h, 
            foc_len=foc_len, 
            sensor_w=sensor_w, 
            sensor_h=sensor_h,
            max_vis_dis=1000,
            digital_zoom_ratio=digital_zoom_ratio
        )

        img = cv2.imread(img_path)
        pix_x, pix_y = None, None
        
        for test_lon, test_lat in [

            (114.1765550,30.6034229),
            (114.1765657,30.6034559),
            (114.1765805,30.6034498),
            (114.1765706,30.6034200),
            
            
            # (114.1765171,30.6034085),
            # (114.1765909,30.6034126),
            # (114.1765998,30.6034389),
            # (114.1765258,30.6034294),
            # (114.1765379,30.6034644),
            # (114.1765617,30.6035297),
            
            # (114.1765660,30.6034771),
            # (114.1765684,30.6034536),
            # (114.1765829,30.6034469),
            # (114.1765829,30.6034469),
            # (114.1765717,30.6034167),
            # (114.1765192,30.6034069),
            # (114.1765274,30.6034282),
            # (114.1765396,30.6034633),
            # (114.1765626,30.6035284),
            # (114.1766010,30.6034374),
            # (114.1765917,30.6034104)
            
            
            
            
            
        ]:
            import time
            t1 = time.time_ns()
            pix_x, pix_y = t.get_image_coord(test_lon, test_lat)
            t2 = time.time_ns()
            img = cv2.circle(img, (int(pix_x), int(pix_y)), 10, (0, 0, 255), -1)

            pix_x, pix_y = t.get_image_coord(drone_lng, drone_lat)
            img = cv2.circle(img, (int(pix_x), int(pix_y)), 10, (0, 255, 255), -1)
        # if(focus_ind!=4):
        #     continue
        
        
        test_points = [(0, 0), (img_w, 0), (0, img_h), (img_w, img_h)]
        test_points_position = []
        test_points_dist = []
        for point in test_points:
            lon, lat = t.get_rel_geo(point[0], point[1])
            test_points_position.append((lon, lat))
     
        lon0, lat0 = test_points_position[0]
        lon1, lat1 = test_points_position[1]
        lon2, lat2 = test_points_position[2]
        lon3, lat3 = test_points_position[3]
        test_points_dist.append(haversine(lon0, lat0, lon1, lat1))
        test_points_dist.append(haversine(lon0, lat0, lon2, lat2))
        print(test_points_dist)
        
        
        
        file_name,file_suffix = file.split('.')[0],file.split('.')[1]
        new_file  = file_name + '_' + rf'{rel_alt}' +'_' +rf'{focus_ind}'+ '_.' + file_suffix
        cv2.imwrite(os.path.join(out_path, new_file), img)
            
def test3():
    # 给定的四个经纬度坐标
    coords = [
        (114.1765709,30.6034141),
        (114.1765715,30.6034188),
    ]

    # 计算两两之间的距离
    num_coords = len(coords)
    for i in range(num_coords):
        for j in range(i + 1, num_coords):
            lon1, lat1 = coords[i]
            lon2, lat2 = coords[j]
            dist = haversine(lon1, lat1, lon2, lat2)
            print(f"坐标 {i + 1} 和坐标 {j + 1} 之间的距离: {dist:.2f} 米")


def pixel_to_latlon_matrix(image_resolution, camera_params, drone_params):
    # 创建坐标网格
    x_coords, y_coords = np.meshgrid(np.arange(image_resolution[0]), np.arange(image_resolution[1]))
    
    # 1. 像素坐标转换为归一化图像平面坐标
    x_pixel = (x_coords - image_resolution[0] / 2) * camera_params['sensor_size'][0] / image_resolution[0]
    y_pixel = (y_coords - image_resolution[1] / 2) * camera_params['sensor_size'][1] / image_resolution[1]
    
    # 2. 归一化图像平面坐标转换为相机坐标系
    Z_c = camera_params['focal_length'] / 1000  # 转换为米
    X_c = x_pixel * Z_c / camera_params['focal_length']
    Y_c = y_pixel * Z_c / camera_params['focal_length']
    
    # 3. 相机坐标系转换到无人机的世界坐标系
    pitch, roll, yaw = np.radians(drone_params['angles'])
    R = rotation_matrix(pitch, roll, yaw)
    world_coords = np.dot(R, np.array([X_c.flatten(), Y_c.flatten(), Z_c * np.ones_like(X_c.flatten())]))
    
    # 4. 计算地理坐标系（经纬度）
    drone_lat = drone_params['latitude']
    drone_lon = drone_params['longitude']
    
    latlon_matrix = np.zeros((image_resolution[1], image_resolution[0], 2))
    
    # 利用批量计算的世界坐标
    dX = world_coords[0, :].reshape(image_resolution[1], image_resolution[0])
    dY = world_coords[1, :].reshape(image_resolution[1], image_resolution[0])
    
    lat, lon = world_to_latlon_batch(dX, dY, drone_lat, drone_lon)
    
    latlon_matrix[:, :, 0] = lat
    latlon_matrix[:, :, 1] = lon
    
    # 计算图像的实际物理尺寸
    image_width_meters = camera_params['sensor_size'][0] * (image_resolution[0] / camera_params['focal_length']) * 1000
    image_height_meters = camera_params['sensor_size'][1] * (image_resolution[1] / camera_params['focal_length']) * 1000
    
    return latlon_matrix, image_width_meters, image_height_meters

def rotation_matrix(pitch, roll, yaw):
    R_x = np.array([
        [1, 0, 0],
        [0, np.cos(roll), -np.sin(roll)],
        [0, np.sin(roll), np.cos(roll)]
    ])
    
    R_y = np.array([
        [np.cos(pitch), 0, np.sin(pitch)],
        [0, 1, 0],
        [-np.sin(pitch), 0, np.cos(pitch)]
    ])
    
    R_z = np.array([
        [np.cos(yaw), -np.sin(yaw), 0],
        [np.sin(yaw), np.cos(yaw), 0],
        [0, 0, 1]
    ])
    
    return np.dot(R_z, np.dot(R_y, R_x))

def world_to_latlon_batch(dX, dY, drone_lat, drone_lon):
    a = 6378137.0  # Semi-major axis in meters
    f = 1 / 298.257223563  # Flattening
    b = a * (1 - f)  # Semi-minor axis
    
    lat_rad = np.radians(drone_lat)
    
    N = a / np.sqrt(1 - (2*f - f**2) * np.sin(lat_rad)**2)
    
    m_per_deg_lat = (np.pi / 180) * (a * (1 - f)) / (1 - (2*f - f**2) * np.sin(lat_rad)**2)**1.5
    m_per_deg_lon = (np.pi / 180) * (N * np.cos(lat_rad))
    
    delta_lat = dY / m_per_deg_lat
    delta_lon = dX / m_per_deg_lon
    
    object_lat = drone_lat + delta_lat
    object_lon = drone_lon + delta_lon
    
    return object_lat, object_lon



def test4():
    root_path = r'/mnt/nfs_105/dataset/zc2025040314/'
    for file in os.listdir(root_path):
        # if(file!='org_5bcdabc85e44bbe5_1740641308000.jpg'):
        #     continue
        img_path = os.path.join(root_path, file)
        exif = get_exif(img_path)
        info = get_img_info(img_path)
    
        fix_info = lambda x: float(x[1:]) if x[0] == '+' else float(x)
        gimbal_yaw = fix_info(info['GimbalYawDegree'])
        gimbal_pitch = fix_info(info['GimbalPitchDegree'])
        rel_alt = fix_info(info['RelativeAltitude']) 
        drone_lat = fix_info(info['GpsLatitude'])
        drone_lng = fix_info(info['GpsLongitude'])
        digital_zoom_ratio = exif['DigitalZoomRatio']
        img_w = exif['ExifImageWidth']
        img_h = exif['ExifImageHeight']
        foc_len = exif['FocalLength']
        
        # 示例使用
        camera_params = {
            'focal_length': foc_len,  # in mm
            'sensor_size': (6.4, 4.8),  # in mm, (width, height)
            # 'image_resolution': (img_w, img_h)  # in pixels, (width, height)
            'image_resolution': (100, 50)
        }

        drone_params = {
            'latitude': 30.6034220,  # degrees
            'longitude': 114.1765548,  # degrees
            'altitude': rel_alt,  # meters
            'angles': (gimbal_pitch, 0, gimbal_yaw)  # degrees, (pitch, roll, yaw)
        }
    
        
        if float(gimbal_pitch) > -10:  #删除水平图片
            try:
                os.remove(img_path)
                # print(gimbal_pitch)
                print(f"已删除图片: {img_path}")
            except Exception as e:
                print(f"删除图片 {img_path} 时出错: {e}")
        # print(file,digital_zoom_ratio,gimbal_yaw,gimbal_pitch,rel_alt,foc_len)
        # print('========================================')

        # latlon_matrix, image_width_meters, image_height_meters = pixel_to_latlon_matrix(camera_params['image_resolution'], camera_params, drone_params)

        # print(f'LatLon Matrix Shape: {latlon_matrix.shape}')
        # print(f'Image Width: {image_width_meters:.2f} meters')
        # print(f'Image Height: {image_height_meters:.2f} meters')




if __name__ == '__main__':
    # test2()
    # test3()
    test4()