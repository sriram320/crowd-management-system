# webcam_feed_handler.py
"""
WebcamFeedHandler module
- Captures frames from the default USB webcam at ~1 FPS.
- Runs YOLOv10n person detection.
- Implements a lightweight SORT‑like centroid tracker to assign persistent IDs.
- Detects line‑crossing at x = 320 (entry point) and counts unique entries.
- Provides `get_total_entered()` to retrieve the cumulative count.
- Draws bounding boxes around detected persons.
"""

import cv2
import threading
import time
from ultralytics import YOLO
import numpy as np

# (Custom Tracker removed in favor of native Ultralytics BoT-SORT ReID)

# ---------- Webcam feed handler ----------
class WebcamFeedHandler(threading.Thread):
    def __init__(self, line_x=320, fps=1):
        super().__init__(daemon=True)
        self.line_x = line_x
        self.fps = fps
        self.cap = cv2.VideoCapture(0)
        self.model = YOLO('yolov10n.pt')  # auto‑download if missing
        self.threat_model = YOLO('threat_model.pt') # Custom trained weapon detection model
        self.total_entered = 0
        self.crossed_ids = set() # Track IDs that have already crossed
        self.threat_detected = False
        self.detected_items = []
        self._stop_event = threading.Event()
        self.frame = None
        self.lock = threading.Lock()

    def run(self):
        while not self._stop_event.is_set():
            ret, frame = self.cap.read()
            if not ret:
                print("[Webcam] Failed to read frame")
                time.sleep(1 / self.fps)
                continue
            # YOLO inference and Tracking with BoT-SORT for ReID
            # persist=True keeps tracking history across frames
            results = self.model.track(frame, classes=[0], persist=True, tracker="botsort.yaml", verbose=False)
            
            # Use plot() for initial drawing (includes BoT-SORT IDs and trails if configured)
            annotated_frame = results[0].plot()
            
            # Check line crossing if there are valid detections with IDs
            if results[0].boxes is not None and results[0].boxes.id is not None:
                boxes = results[0].boxes.xyxy.cpu().numpy()
                track_ids = results[0].boxes.id.cpu().numpy().astype(int)
                
                for box, track_id in zip(boxes, track_ids):
                    x1, y1, x2, y2 = box
                    cx = (x1 + x2) / 2
                    
                    if track_id not in self.crossed_ids and cx >= self.line_x:
                        self.total_entered += 1
                        self.crossed_ids.add(track_id)
            
            # Threat Detection (run custom model on the same frame)
            threat_results = self.threat_model(frame, verbose=False)
            
            threat_detected = False
            detected_items = set()
            
            if threat_results[0].boxes is not None:
                for box in threat_results[0].boxes:
                    cls_id = int(box.cls[0].item())
                    conf = float(box.conf[0].item())
                    
                    # Exclude 'person' (class 5 in the dataset). We only flag weapons/items:
                    # 0:'Gunmen', 1:'Rifle', 2:'blunt object', 3:'knife', 4:'knife_attacker', 
                    # 6:'pistol', 7:'shot-gun', 8:'submachine-gun'
                    if cls_id != 5 and conf > 0.40:
                        threat_detected = True
                        item_name = threat_results[0].names[cls_id]
                        detected_items.add(item_name)
                        
                        # Draw a stark Red Bounding Box for the threat
                        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                        cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
                        cv2.putText(annotated_frame, f"THREAT: {item_name}", (x1, max(y1 - 10, 0)),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                        
            # Store threat info so telemetry_compiler can pull it
            with self.lock:
                self.threat_detected = threat_detected
                self.detected_items = list(detected_items)
            
            # Draw entry line
            cv2.line(annotated_frame, (self.line_x, 0), (self.line_x, annotated_frame.shape[0]), (255, 0, 0), 2)
            
            # Store latest frame for external use
            with self.lock:
                self.frame = annotated_frame.copy()
            time.sleep(1 / self.fps)


        self.cap.release()

    def stop(self):
        self._stop_event.set()
        self.join()

    def get_total_entered(self):
        return self.total_entered

    def get_latest_frame(self):
        with self.lock:
            return self.frame.copy() if self.frame is not None else None

if __name__ == "__main__":
    handler = WebcamFeedHandler()
    handler.start()
    try:
        while True:
            f = handler.get_latest_frame()
            if f is not None:
                cv2.imshow("Webcam Feed", f)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        handler.stop()
        cv2.destroyAllWindows()
