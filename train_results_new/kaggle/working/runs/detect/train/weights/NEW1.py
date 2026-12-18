# ==========================================================
# SORTIFY SMART WASTE SORTER
# Wi-Fi VERSION
#
# PC / YOLO
#      |
#      | Wi-Fi
#      v
# ESP32 HOTSPOT
#      |
#      v
# Digital Output Pins
#
# Date: 03/09/2025
# Author: Rosey
#
# Classes:
# Bottle
# Can
# Nylon
# Organic Wastes
# ==========================================================


import cv2
import socket
import time

from ultralytics import YOLO


# ----------------------------------------------------------
# LOAD TRAINED MODEL
# ----------------------------------------------------------

model = YOLO("best.pt")

print("Model loaded successfully")
print("Classes:", model.names)


# ----------------------------------------------------------
# CONNECT TO ESP32 THROUGH WIFI
# ----------------------------------------------------------

ESP32_IP = "192.168.4.1"
ESP32_PORT = 5000

esp32 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:

    esp32.connect((ESP32_IP, ESP32_PORT))

    print("--------------------------------")
    print("Connected to ESP32 successfully")
    print("ESP32 IP:", ESP32_IP)
    print("Port:", ESP32_PORT)

except Exception as e:

    print("Could not connect to ESP32")
    print("Error:", e)

    exit()


# ----------------------------------------------------------
# OPEN CAMERA
# ----------------------------------------------------------

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():

    print("Error: Could not open webcam")

    esp32.close()

    exit()

print("Camera started")


# ----------------------------------------------------------
# SORTING CONTROL
# ----------------------------------------------------------

last_detection_time = 0

# Time between sorting operations
cooldown = 5


# ----------------------------------------------------------
# MAIN LOOP
# ----------------------------------------------------------

while True:

    ret, frame = cap.read()

    if not ret:

        print("Could not read camera frame")

        break


    # ------------------------------------------------------
    # YOLO DETECTION
    # ------------------------------------------------------

    results = model.predict(
        source=frame,
        conf=0.92,
        iou=0.45,
        imgsz=640,
        verbose=False
    )

    result = results[0]


    # ------------------------------------------------------
    # SELECT HIGHEST CONFIDENCE DETECTION
    # ------------------------------------------------------

    if len(result.boxes) > 0:

        best_index = result.boxes.conf.argmax()

        best_box = result.boxes[best_index]

        cls = int(best_box.cls)

        label = model.names[cls]

        confidence = float(best_box.conf)


        # Keep only highest-confidence box
        result.boxes = result.boxes[
            best_index:best_index + 1
        ]


        # --------------------------------------------------
        # CHECK COOLDOWN
        # --------------------------------------------------

        current_time = time.time()

        if current_time - last_detection_time >= cooldown:

            command = None


            # ----------------------------------------------
            # CLASS TO COMMAND
            # ----------------------------------------------

            if label == "Bottle":

                command = "B"

            elif label == "Can":

                command = "C"

            elif label == "Nylon":

                command = "N"

            elif label == "Organic Wastes":

                command = "O"


            # ----------------------------------------------
            # SEND COMMAND THROUGH WIFI
            # ----------------------------------------------

            if command is not None:

                print("--------------------------------")
                print("Detected:", label)

                print(
                    "Confidence:",
                    round(confidence * 100, 2),
                    "%"
                )

                print(
                    "Command sent to ESP32:",
                    command
                )


                try:

                    esp32.sendall(command.encode())

                    print("Command transmitted successfully")
                    command="p"


                    # --------------------------------------
                    # RECEIVE ESP32 CONFIRMATION
                    # --------------------------------------

                    esp32.settimeout(0.5)

                    try:

                        response = esp32.recv(1024).decode()

                        if response:
                            print(
                                "ESP32:",
                                response.strip()
                            )

                    except socket.timeout:

                        pass

                    esp32.settimeout(None)


                    # Start cooldown
                    last_detection_time = current_time


                except Exception as e:

                    print("Error sending command to ESP32:")
                    print(e)

                    break


    # ------------------------------------------------------
    # DISPLAY DETECTION
    # ------------------------------------------------------

    annotated_frame = result.plot()

    cv2.imshow(
        "SORTIFY SMART WASTE SORTER",
        annotated_frame
    )


    # ------------------------------------------------------
    # QUIT WITH Q
    # ------------------------------------------------------

    if cv2.waitKey(1) & 0xFF == ord("q"):

        break


# ----------------------------------------------------------
# CLEAN UP
# ----------------------------------------------------------

cap.release()

cv2.destroyAllWindows()

esp32.close()

print("Program ended")