# camera.py

from picamera2 import Picamera2
import cv2
import time
import shared_data as sd

def camera_loop():
    picam2 = Picamera2()

    picam2.preview_configuration.main.size = (320, 240)
    picam2.preview_configuration.main.format = "RGB888"
    picam2.preview_configuration.controls.FrameRate = 20
    picam2.configure("preview")
    picam2.start()

    while sd.running:
        frame = picam2.capture_array()
        frame = cv2.rotate(frame, cv2.ROTATE_180)

        with sd.camera_lock:
            sd.camera_frame = frame.copy()

        time.sleep(0.05)

    picam2.stop()
