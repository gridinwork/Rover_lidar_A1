# motion_control.py

import time, math, random
import RPi.GPIO as GPIO
import shared_data as sd

# GPIO pins
IN1, IN2, ENA = 17, 27, 18
IN3, IN4, ENB = 22, 23, 13

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
for p in [IN1, IN2, ENA, IN3, IN4, ENB]:
    GPIO.setup(p, GPIO.OUT)

pwm_left = GPIO.PWM(ENA, 1000)
pwm_right = GPIO.PWM(ENB, 1000)
pwm_left.start(0)
pwm_right.start(0)

def pwm(left, right):
    pwm_left.ChangeDutyCycle(left)
    pwm_right.ChangeDutyCycle(right)

def motor_stop():
    pwm(0, 0)
    GPIO.output(IN1,0); GPIO.output(IN2,0)
    GPIO.output(IN3,0); GPIO.output(IN4,0)

def forward(spd):
    pwm(spd, spd)
    GPIO.output(IN1,1); GPIO.output(IN2,0)
    GPIO.output(IN3,0); GPIO.output(IN4,1)

def backward(spd):
    pwm(spd, spd)
    GPIO.output(IN1,0); GPIO.output(IN2,1)
    GPIO.output(IN3,1); GPIO.output(IN4,0)

def left_turn(spd, ang):
    coef = min(ang, 90) / 90
    pwm(spd*(1 - coef), spd)
    GPIO.output(IN1,0); GPIO.output(IN2,1)
    GPIO.output(IN3,0); GPIO.output(IN4,1)

def right_turn(spd, ang):
    coef = min(ang, 90) / 90
    pwm(spd, spd*(1 - coef))
    GPIO.output(IN1,1); GPIO.output(IN2,0)
    GPIO.output(IN3,1); GPIO.output(IN4,0)

# === AUTO ===
TURN_ANGLE = 30
TURN_COOLDOWN = 0.8
SCALE = 0.18
CART_HALF = 250
ROUTE_LEN = 1000
RED_MAX = 300
YELLOW_MAX = 600

def to_xy(angle, dist):
    rad = math.radians(angle)
    return dist*SCALE*math.sin(rad), dist*SCALE*math.cos(rad)

def analyze_points():
    red_inside, yellow_inside, left_red, right_red = [], [], [], []

    with sd.points_lock:
        pts = sd.points_data[:]

    for a, d in pts:
        x, y = to_xy(a, d)
        if y < 0 or y > ROUTE_LEN:
            continue

        if -CART_HALF <= x <= CART_HALF:
            if d < RED_MAX: red_inside.append((a,d))
            elif d < YELLOW_MAX: yellow_inside.append((a,d))

        if x < -CART_HALF and d < RED_MAX:
            left_red.append((a,d))
        if x > CART_HALF and d < RED_MAX:
            right_red.append((a,d))

    return red_inside, yellow_inside, left_red, right_red

def decide_motion():
    red_inside, yellow_inside, left_red, right_red = analyze_points()

    if red_inside:
        if left_red and right_red: return "STOP", 30
        if left_red: return "RIGHT", 30
        if right_red: return "LEFT", 30
        return "RIGHT", 30

    if yellow_inside:
        L = sum(1 for a,d in yellow_inside if a < 0)
        R = sum(1 for a,d in yellow_inside if a > 0)
        if L < R: return "LEFT", 40
        if R < L: return "RIGHT", 40
        return random.choice([("LEFT", 40), ("RIGHT", 40)])

    return "FORWARD", 30

def auto_motion_loop():
    while sd.running:
        if not sd.auto_enabled:
            time.sleep(0.05)
            continue

        cmd, spd = decide_motion()
        now = time.time()

        if now - sd.last_cmd_time < TURN_COOLDOWN:
            time.sleep(0.05)
            continue

        sd.last_cmd_time = now
        sd.current_cmd = cmd
        sd.current_speed = spd

        if cmd == "FORWARD": forward(spd)
        elif cmd == "BACKWARD": backward(spd)
        elif cmd == "LEFT": left_turn(spd, TURN_ANGLE)
        elif cmd == "RIGHT": right_turn(spd, TURN_ANGLE)
        else: motor_stop()

        time.sleep(0.05)
