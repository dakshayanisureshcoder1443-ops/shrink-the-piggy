import time
import cv2
import numpy as np
import serial

SERIAL_PORT = "COM7"
BAUD_RATE = 9600
DANGER_CM = 45

ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.05)
cap = cv2.VideoCapture(0)

prev_gray = None
pig_size = 1.0          # 1.0 = full size -> 0.0 = popped
last_hit_time = 0.0
hit_cooldown = 0.45     # seconds between punches

while True:
    # 1. Read latest distance from Arduino if available
    distance_cm = 999
    while ser.in_waiting:
        line = ser.readline().decode("utf-8", errors="ignore").strip()
        if line.isdigit():
            distance_cm = int(line)

    too_close = distance_cm < DANGER_CM

    # 2. Read webcam frame and detect punch motion in center box
    ret, frame = cap.read()
    if not ret:
        break
    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (15, 15), 0)

    now = time.time()
    if prev_gray is not None and not too_close:
        diff = cv2.absdiff(prev_gray, gray)
        _, thresh = cv2.threshold(diff, 35, 255, cv2.THRESH_BINARY)

        # Center punch zone (where the Piggy is projected)
        x1, y1, x2, y2 = int(w * 0.3), int(h * 0.25), int(w * 0.7), int(h * 0.75)
        roi = thresh[y1:y2, x1:x2]
        motion_pixels = cv2.countNonZero(roi)

        if motion_pixels > 2500 and (now - last_hit_time) > hit_cooldown:
            last_hit_time = now
            pig_size = max(0.0, pig_size - 0.12)
            print(f"PUNCH! Piggy size: {pig_size:.2f}")
            if pig_size == 0.0:
                print("PIGGY POPPED! Trigger challenge!")
                pig_size = 1.0

    prev_gray = gray

    # Debug preview window (move game UI onto projector display)
    cv2.rectangle(frame, (int(w * 0.3), int(h * 0.25)), (int(w * 0.7), int(h * 0.75)), (0, 255, 180), 2)
    status = "TOO CLOSE! STEP BACK" if too_close else f"Dist: {distance_cm}cm | Pig: {int(pig_size*100)}%"
    cv2.putText(frame, status, (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 80, 255) if too_close else (255, 255, 255), 2)
    cv2.imshow("Python Tracker", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
ser.close()
cv2.destroyAllWindows()
