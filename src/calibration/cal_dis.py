import math

def haversine_distance(lat1, lng1, lat2, lng2):
    # 将角度转换为弧度
    lat1, lng1, lat2, lng2 = map(math.radians, [lat1, lng1, lat2, lng2])
    
    # 纬度差和经度差
    delta_lat = lat2 - lat1
    delta_lng = lng2 - lng1
    
    # 哈弗赛公式
    a = math.sin(delta_lat / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lng / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    # 地球平均半径，单位：米
    earth_radius = 6371000
    
    # 计算距离
    distance = earth_radius * c
    return distance

def calculate_pixel_distance(x1, y1, x2, y2):
    """计算两个像素点之间的距离"""
    distance = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
    return distance


if __name__ == '__main__':
    # 使用给定的坐标计算距离
    lng1, lat1 = 118.02612171065013,24.412544565824774
    lng2, lat2 = 118.026079442, 24.412509711
    distance = haversine_distance(lat1, lng1, lat2, lng2)
    print(f"Distance: {distance} meters")

    p1, p2 = 2011.3217769307296, 912.2035574151034
    p3, p4 = 2024, 953
    print(f'pix_dis = {calculate_pixel_distance(p1, p2, p3, p4)}')