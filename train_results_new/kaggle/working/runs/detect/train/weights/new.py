# ==========================================================
# SORTIFY SMART WASTE SORTER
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
import serial
import time
from ultralytics import YOLO


# ----------------------------------------------------------
# LOAD TRAINED MODEL
# ----------------------------------------------------------

model = YOLO("best.pt")

print("Model loaded successfully")
print("Classes:", model.names)


# ----------------------------------------------------------
# CONNECT TO ARDUINO UNO
# ----------------------------------------------------------

arduino = serial.Serial(
    "COM16",
    9600,
    timeout=1
)

# Arduino resets when serial connection opens
time.sleep(2)

print("Arduino connected successfully")


# ----------------------------------------------------------
# OPEN CAMERA
# ----------------------------------------------------------

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("Error: Could not open webcam")
    arduino.close()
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
        conf=0.91,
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
            # CLASS TO PARTITION COMMAND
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
            # SEND COMMAND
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
                    "Command sent to Arduino:",
                    command
                )


                arduino.write(command.encode())

                # Make sure the command is sent
                arduino.flush()


                # Start cooldown
                last_detection_time = current_time


    # ------------------------------------------------------
    # DISPLAY DETECTION
    # ------------------------------------------------------

    annotated_frame = result.plot()

    cv2.imshow(
        "SORTIFY SMART WASTE SORTER",
        annotated_frame
    )


    # Quit with Q
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


# ----------------------------------------------------------
# CLEAN UP
# ----------------------------------------------------------

cap.release()

cv2.destroyAllWindows()

arduino.close()

print("Program ended")