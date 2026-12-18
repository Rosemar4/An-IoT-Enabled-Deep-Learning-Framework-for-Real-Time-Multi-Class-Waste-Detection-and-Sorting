#==========================================================
# Date: 03/09/2025
# Author: Rosey
#
# AIM:
# Smart Waste Sorting Bin using Computer Vision
#
# Classes:
# Bottle
# Can
# Nylon
# Organic Wastes
#
# Hardware:
# ESP32
# USB Webcam
#
#==========================================================

import cv2
import serial
import time
from ultralytics import YOLO

# -----------------------------
# Load YOLO Model
# -----------------------------
model = YOLO("best.pt")

print("Model Loaded Successfully")
print(model.names)

# -----------------------------
# Connect to ESP32
# -----------------------------
esp32 = serial.Serial("COM6",9600)

time.sleep(3)

print("ESP32 Connected")

# -----------------------------
# Open Webcam
# -----------------------------
cap = cv2.VideoCapture(0)

last_command = ""
last_detection_time = 0

cooldown = 4      # seconds

print("Camera Started")

while True:

    ret, frame = cap.read()

    if not ret:
        break

    results = model.predict(
        source=frame,
        conf=0.87,
        iou=0.45,
        imgsz=640,
        verbose=False
    )

    result = results[0]

    command = None

    # Detect only ONE object
    if len(result.boxes) > 0:

        best_index = result.boxes.conf.argmax()

        best_box = result.boxes[best_index]

        cls = int(best_box.cls)

        label = model.names[cls]

        confidence = float(best_box.conf)

        # Draw only the best prediction
        result.boxes = result.boxes[best_index:best_index+1]

        current_time = time.time()

        if current_time - last_detection_time > cooldown:

            if label == "Bottle":
                command = "B"

            elif label == "Can":
                command = "C"

            elif label == "Nylon":
                command = "N"

            elif label == "Organic Wastes":
                command = "O"

            if command is not None:

                print("--------------------------------")
                print("Detected :", label)
                print("Confidence :", round(confidence*100,2),"%")
                print("Sending :", command)

                esp32.write(command.encode())

                last_command = command
                last_detection_time = current_time

    annotated_frame = result.plot()

    cv2.imshow("SORTIFY SMART BIN", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

esp32.close()

print("Program Ended")