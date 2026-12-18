# Date: 03/09/2025
#Author: Rosey

#Aim: To use my custom dataset and my trained model to test and perform object detection
# A smart sorting bin which actually sorts out bins into various classes be it nylon,bottles or cans
# Data was collected: About 200 samples of plastic bottles, nylon and cans were snapped
#  
#Job Status: COMPLETED!

#import all neccessary libraries


import cv2
from ultralytics import YOLO

# Load the trained model
model = YOLO("best.pt")

# Open webcam
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()

    if not ret:
        break

    # Perform object detection
    results = model.predict(
        source=frame,
        conf=0.91,      # Ignore predictions below 91%
        iou=0.45,       # Remove overlapping boxes
        imgsz=640,
        verbose=False
    )

    result = results[0]

    # Keep only the highest-confidence detection
    if len(result.boxes) > 0:
        best_index = result.boxes.conf.argmax()
        result.boxes = result.boxes[best_index:best_index + 1]

    # Draw detection
    annotated_frame = result.plot()

    # Display result
    cv2.imshow("YOLOv8 Detection", annotated_frame)

    # Exit when 'q' is pressed
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release resources
cap.release()
cv2.destroyAllWindows()