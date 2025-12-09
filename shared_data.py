# shared_data.py

import threading

# LiDAR
points_data = []
points_lock = threading.Lock()

# Камера
camera_frame = None
camera_lock = threading.Lock()

# Состояния
running = True
auto_enabled = False

# Управление
manual_speed = 30
current_cmd = "STOP"
current_speed = 0
last_cmd_time = 0
