# lidar_core.py

import time
import serial.tools.list_ports
from rplidar import RPLidar
import shared_data as sd

BAUDRATE = 115200
MIN_DIST = 200
MAX_DIST = 2000
SCAN_ARC = 90

def lidar_thread():
    while sd.running:
        port = None
        for p in serial.tools.list_ports.comports():
            if "USB" in p.device or "ACM" in p.device:
                port = p.device

        if port is None:
            time.sleep(1)
            continue

        try:
            lidar = RPLidar(port, baudrate=BAUDRATE)
            lidar._serial.reset_input_buffer()
            lidar.start_motor()
            print("LIDAR подключён")

            for scan in lidar.iter_scans(max_buf_meas=500):
                local = []
                for _, angle, dist in scan:
                    if MIN_DIST < dist < MAX_DIST:
                        a = (angle + 180) % 360 - 180
                        if -SCAN_ARC/2 <= a <= SCAN_ARC/2:
                            local.append((a, dist))

                with sd.points_lock:
                    sd.points_data = local

                if not sd.running:
                    break

        except Exception as e:
            print("LIDAR ERROR:", e)

        try:
            lidar.stop()
            lidar.stop_motor()
            lidar.disconnect()
        except:
            pass

        time.sleep(1)
