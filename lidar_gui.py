# lidar_gui.py

import time, math, pygame
import shared_data as sd
import cv2
import numpy as np
from motion_control import forward, backward, left_turn, right_turn, motor_stop

RED_MAX, YELLOW_MAX, GREEN_MAX, BLUE_MAX = 300, 600, 1000, 1500
SCAN_ARC = 90
SCALE = 0.18

def run_gui():
    pygame.init()
    info = pygame.display.Info()
    W, H = int(info.current_w * 0.8), int(info.current_h * 0.8)
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("ROBOT VIEW")
    cx, cy = W//2, int(H*0.9)
    font = pygame.font.SysFont("Arial", 22)

    cam_w, cam_h = int(W * 0.3), int(H * 0.4)
    cam_pos = (W - cam_w - 10, 10)

    def draw_ranges():
        for r, col in [
            (RED_MAX, (255,0,0)),
            (YELLOW_MAX, (255,255,0)),
            (GREEN_MAX, (0,255,0)),
            (BLUE_MAX, (0,180,255))
        ]:
            pygame.draw.arc(screen, col,
                (cx - r*SCALE, cy - r*SCALE, 2*r*SCALE, 2*r*SCALE),
                math.radians(90 - SCAN_ARC/2),
                math.radians(90 + SCAN_ARC/2), 3)

    def draw_points():
        with sd.points_lock:
            pts = sd.points_data[:]
        for a, d in pts:
            if d < RED_MAX: col = (255,80,80)
            elif d < YELLOW_MAX: col = (255,255,130)
            elif d < GREEN_MAX: col = (120,255,120)
            else: col = (120,200,255)
            x = cx + d*SCALE*math.sin(math.radians(a))
            y = cy - d*SCALE*math.cos(math.radians(a))
            pygame.draw.circle(screen, col, (int(x), int(y)), 3)

    def draw_arrow():
        size = 80
        col = (0,255,0)
        cmd = sd.current_cmd
        if cmd == "FORWARD":
            pygame.draw.polygon(screen, col, [(cx,cy-size),(cx-20,cy),(cx+20,cy)])
        elif cmd == "BACKWARD":
            pygame.draw.polygon(screen, col, [(cx,cy+size),(cx-20,cy),(cx+20,cy)])
        elif cmd == "LEFT":
            pygame.draw.polygon(screen, col, [(cx-size,cy),(cx,cy-20),(cx,cy+20)])
        elif cmd == "RIGHT":
            pygame.draw.polygon(screen, col, [(cx+size,cy),(cx,cy-20),(cx,cy+20)])
        else:
            pygame.draw.rect(screen, col, (cx-25, cy-25, 50, 50))

    def draw_hud():
        mode = "AUTO" if sd.auto_enabled else "MANUAL"
        t1 = font.render(f"MODE: {mode}", True, (255,255,255))
        t2 = font.render(f"CMD:  {sd.current_cmd}", True, (255,255,255))
        t3 = font.render(f"SPD:  {sd.current_speed}%", True, (255,255,255))
        screen.blit(t1, (25,25))
        screen.blit(t2, (25,55))
        screen.blit(t3, (25,85))

    def draw_camera():
        with sd.camera_lock:
            frame = sd.camera_frame.copy() if sd.camera_frame is not None else None
        if frame is not None:
            frame = cv2.resize(frame, (cam_w, cam_h))
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            surf = pygame.image.frombuffer(frame.tobytes(), frame.shape[1::-1], "RGB")
            screen.blit(surf, cam_pos)

    # Главный цикл
    while sd.running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sd.running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    sd.running = False
                if event.key in [pygame.K_LCTRL, pygame.K_RCTRL]:
                    sd.auto_enabled = not sd.auto_enabled
                    if not sd.auto_enabled:
                        motor_stop()

        keys = pygame.key.get_pressed()
        if not sd.auto_enabled:
            if keys[pygame.K_UP]:
                forward(sd.manual_speed); sd.current_cmd = "FORWARD"; sd.current_speed = sd.manual_speed
            elif keys[pygame.K_DOWN]:
                backward(sd.manual_speed); sd.current_cmd = "BACKWARD"; sd.current_speed = sd.manual_speed
            elif keys[pygame.K_LEFT]:
                left_turn(sd.manual_speed, 30); sd.current_cmd = "LEFT"; sd.current_speed = sd.manual_speed
            elif keys[pygame.K_RIGHT]:
                right_turn(sd.manual_speed, 30); sd.current_cmd = "RIGHT"; sd.current_speed = sd.manual_speed
            else:
                motor_stop(); sd.current_cmd = "STOP"; sd.current_speed = 0

        screen.fill((0,0,0))
        draw_ranges()
        draw_points()
        draw_arrow()
        draw_hud()
        draw_camera()
        pygame.display.flip()
        time.sleep(0.02)

    motor_stop()
    pygame.quit()
