import cv2
import numpy as np
import time
import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from geometry_msgs.msg import Point

frame = None
once_image = False

def detect_colored_circles(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    # Диапазоны подправьте под освещение полигона
    ranges = {
        'red':   [(0, 120, 70), (10, 255, 255), (170, 120, 70), (180, 255, 255)],
        'green': [(35, 100, 70), (85, 255, 255)],
        'blue':  [(150, 7, 85),  (200, 20, 120)],
    }
    found = []
    for color, rs in ranges.items():
        if color == 'red':
            mask1 = cv2.inRange(hsv, np.array(rs[0]), np.array(rs[1]))
            mask2 = cv2.inRange(hsv, np.array(rs[2]), np.array(rs[3]))
            mask = mask1 | mask2
        else:
            mask = cv2.inRange(hsv, np.array(rs[0]), np.array(rs[1]))
        cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for c in cnts:
            area = cv2.contourArea(c)
            if area < 200:  # отсечь шум
                continue
            (x, y), r = cv2.minEnclosingCircle(c)
            if r < 60 and position_x != None and position_y != None:
                found.append((color, (float(position_x), float(position_y)), int(r)))
    return found

def image_callback(data):
    global frame, once_image
    if not once_image:
        frame = bridge.imgmsg_to_cv2(data, 'bgr8')

def point_callback(data):
    global position_x, position_y
    position_x = data.x
    position_y = data.y

position_x = None
position_y = None
rospy.init_node('roz_plaz_node') # Обязательно до начала использования rospy
bridge = CvBridge()

def get_detected_arr():
    rospy.Subscriber('pioneer_max_camera/image_raw', Image, image_callback)
    rospy.Subscriber('/geoscan/navigation/local/position', Point, point_callback)
    time.sleep(3)
    detected = detect_colored_circles(frame)
    return detected


