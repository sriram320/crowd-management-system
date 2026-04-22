
import cv2
import cvzone
from ultralytics import YOLO
import math

# Load the model
# Using 'yolov8m.pt' for better accuracy as requested. 
# You can change to 'yolov8n.pt' for speed or 'yolov8l.pt' for even higher accuracy.
model = YOLO('yolov8m.pt')

# Class names for COCO dataset
classNames = ["person", "bicycle", "car", "motorbike", "aeroplane", "bus", "train", "truck", "boat",
              "traffic light", "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat",
              "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe", "backpack",
              "umbrella", "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard", "sports ball",
              "kite", "baseball bat", "baseball glove", "skateboard", "surfboard", "tennis racket",
              "bottle", "wine glass", "cup", "fork", "knife", "spoon", "bowl", "banana", "apple",
              "sandwich", "orange", "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair",
              "sofa", "pottedplant", "bed", "diningtable", "toilet", "tvmonitor", "laptop", "mouse",
              "remote", "keyboard", "cell phone", "microwave", "oven", "toaster", "sink", "refrigerator",
              "book", "clock", "vase", "scissors", "teddy bear", "hair drier", "toothbrush"
              ]

# Initialize webcam
cap = cv2.VideoCapture(0)  # Use 0 for default webcam. Change to video file path if needed.
cap.set(3, 1280) # Set width
cap.set(4, 720)  # Set height

if not cap.isOpened():
    print("Error: Could not open webcam.")
    exit()

print("Starting detection. Press 'q' to quit.")

while True:
    success, img = cap.read()
    if not success:
        print("Failed to read frame.")
        break

    # Run inference
    results = model(img, stream=True)

    for r in results:
        boxes = r.boxes
        for box in boxes:
            # Class Name
            cls = int(box.cls[0])
            currentClass = classNames[cls]

            # Filter for 'person' class only
            if currentClass == "person":
                # Bounding Box
                x1, y1, x2, y2 = box.xyxy[0]
                x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                w, h = x2 - x1, y2 - y1

                # Confidence
                conf = math.ceil((box.conf[0] * 100)) / 100

                # Draw using cvzone
                cvzone.cornerRect(img, (x1, y1, w, h), l=15, rt=2, colorR=(255, 0, 255))
                cvzone.putTextRect(img, f'{currentClass} {conf}', (max(0, x1), max(35, y1)), scale=1, thickness=1, offset=5)

    cv2.imshow("Image", img)
    
    # Exit on 'q' key
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
