import cv2
import serial
import time
from ultralytics import YOLO


# Load model
model = YOLO("best.pt")

print("Model classes:")
print(model.names)


# Connect to ESP32
esp32 = serial.Serial("COM6", 9600)

time.sleep(3)

print("ESP32 connected")


# Open webcam
cap = cv2.VideoCapture(0)


# Prevent continuous repeated sorting
last_detection_time = 0
cooldown = 4


while True:

    ret, frame = cap.read()

    if not ret:
        break


    # Run object detection
    results = model.predict(
        source=frame,
        conf=0.91,
        iou=0.45,
        imgsz=640,
        verbose=False
    )


    result = results[0]


    # Check if an object was detected
    if len(result.boxes) > 0:

        # Find highest-confidence detection
        best_index = result.boxes.conf.argmax()

        best_box = result.boxes[best_index]

        # Get class ID
        cls = int(best_box.cls)

        # Get class name
        label = model.names[cls]

        # Get confidence
        confidence = float(best_box.conf)


        # Draw only the highest-confidence detection
        result.boxes = result.boxes[
            best_index:best_index + 1
        ]


        # Current time
        current_time = time.time()


        # Cooldown
        if current_time - last_detection_time > cooldown:

            command = None


            # Bottle
            if label == "Bottle":
                command = "B"


            # Can
            elif label == "Can":
                command = "C"


            # Nylon
            elif label == "Nylon":
                command = "N"


            # Organic Wastes
            elif label == "Organic Wastes":
                command = "O"


            # Send command
            if command is not None:

                print("--------------------------------")
                print("Detected:", label)
                print("Confidence:", round(confidence * 100, 2), "%")
                print("Command sent:", command)


                esp32.write(command.encode())


                # Start cooldown
                last_detection_time = current_time


    # Annotate frame
    annotated_frame = result.plot()


    # Display frame
    cv2.imshow(
        "SORTIFY SMART WASTE SORTER",
        annotated_frame
    )


    # Quit with Q
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


# Release resources
cap.release()

cv2.destroyAllWindows()

esp32.close()

print("Program ended")