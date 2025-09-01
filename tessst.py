import rospy
import time
from gs_flight import FlightController, CallbackEvent
from gs_board import BoardManager
from gs_interfaces.msg import SimpleBatteryState
from geometry_msgs.msg import Point
from gs_interfaces.srv import Position
import camera_found

rospy.init_node('roz_plaz_node')

coordinates = [ # массив координат точек
    [0.35,1.08],
    [1.75,1.23],
    [3.7,0.73],
    [3.7, -0.65],
    [1.75, -0.65],
    [0.35, -0.65],
    [0.35, -2.6],
    [1.75, -2.6],
    [3.7, -2.6],
    [3.7, -4.5],
    [1.75, -4.5],
    [0.35, -4.5]
]



def battery_callback(data):
    print(f'Battery Charge: {data.charge}')

def point_callback(data):
    global once_position, start_position
    if not once_position:
        start_position = data.x, data.y, data.z
        once_position = True


def callback(event): # функция обработки событй Автопилота
    global ap
    global run
    global coordinates
    global position_number
    global start_x, start_y, start_z
    global detected_arr

    event = event.data
    if event == CallbackEvent.ENGINES_STARTED: # блок обработки события запуска двигателя
        print("engine started")
        ap.takeoff() # отдаем команду взлета
    elif event == CallbackEvent.TAKEOFF_COMPLETE: # блок обработки события завершения взлета
        print("takeoff complite")
        position_number = 0
        start_x, start_y, start_z = start_position
        coordinates.insert(0, [start_x, start_y])
        print(f'Coordinates: {coordinates}')
        ap.goToLocalPoint(start_x, start_y, 1.2, 2)
        print(f'start_x: {start_x}, start_y: {start_y}')
        time.sleep(5)
    elif event == CallbackEvent.POINT_REACHED: # блок обработки события достижения точки
        print(f"point {position_number} reached")
        position_number += 1 # наращиваем счетчик точек
        time.sleep(5)
        get_arr = camera_found.get_detected_arr()
        detected_arr = detected_arr + get_arr
        if position_number < len(coordinates): # проверяем количество текущее количество точек с количеством точек в полетном задании
            ap.goToLocalPoint(coordinates[position_number][0], coordinates[position_number][1], 1.2, 5) # отдаем команду полета в точку
        else:
            ap.goToLocalPoint(start_x, start_y, start_z + 0.3, 5)
            time.sleep(4)
            ap.landing() # отдаем команду посадки
            time.sleep(4)
            print(f'Detected arr: {detected_arr}, Detected count: {len(detected_arr)}')
            ap.disarm()
    elif event == CallbackEvent.COPTER_LANDED: # блок обработки события приземления
        print("finish programm")
        run = False # прекращем программу

once = False
run = True
once_position = False
start_position = None
detected_arr = []

board = BoardManager() # создаем объект бортового менеджера
ap = FlightController(callback)

while not rospy.is_shutdown() and run:
    if board.runStatus() and not once:
            rospy.loginfo("Start program")
            time.sleep(1)
            rospy.Subscriber('/geoscan/navigation/local/position', Point, point_callback)
            ap.preflight() 
            once = True
    pass