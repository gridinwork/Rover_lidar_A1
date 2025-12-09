# main.py

import threading
from lidar_core import lidar_thread
from motion_control import auto_motion_loop
from camera import camera_loop
from lidar_gui import run_gui
import shared_data as sd

def main():
    print("▶ Запуск системы")
    threading.Thread(target=lidar_thread, daemon=True).start()
    threading.Thread(target=auto_motion_loop, daemon=True).start()
    threading.Thread(target=camera_loop, daemon=True).start()
    run_gui()
    sd.running = False
    print("✅ Работа завершена")

if __name__ == "__main__":
    main()
