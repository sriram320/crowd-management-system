# entry_detector.py
"""
YOLOv10 based entry detection with line‑crossing logic.
- Consumes frames from `capture_manager.CaptureManager` for camera "Cam_01_Entry".
- Runs inference at ≤1 FPS to keep CPU usage low.
- Counts total entries and computes entry rate per minute.
- Emits results via a simple callback or shared variable for downstream steps.
"""
import time
import threading
import cv2
import numpy as np
from ultralytics import YOLO

# Load YOLO model (nano variant for speed)
# Ultralytics will auto-download this if not present
MODEL_PATH = "yolov8n.pt" 
model = YOLO(MODEL_PATH)

# Define virtual line (y coordinate)
LINE_Y = 300

class EntryDetector(threading.Thread):
    def __init__(self, get_frame_func, callback=None, name="entry_detector"):
        super().__init__(daemon=True)
        self.get_frame = get_frame_func
        self.callback = callback
        self.name = name
        self.total_entered = 0
        self.last_timestamp = time.time()
        self.entries_last_min = 0
        self._stop_event = threading.Event()
        self._recent_entries = []  # timestamps of recent entries for rate calculation

    def run(self) -> None:
        while not self._stop_event.is_set():
            frame = self.get_frame("Cam_01_Entry")
            if frame is None:
                time.sleep(0.1)
                continue
            
            # Run inference
            start = time.time()
            results = model(frame, verbose=False)
            
            # Process boxes
            for box in results[0].boxes:
                # Class 0 is person in COCO
                if int(box.cls[0]) != 0:
                    continue
                
                # Get coordinates
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                cx = int((x1 + x2) / 2)
                cy = int((y1 + y2) / 2)
                
                # Crossing logic
                if cy > LINE_Y and cy - 10 < LINE_Y: 
                    self.total_entered += 1
                    self._recent_entries.append(time.time())
            
            # Compute rate per minute
            now = time.time()
            self._recent_entries = [t for t in self._recent_entries if now - t <= 60]
            self.entries_last_min = len(self._recent_entries)
            
            if self.callback:
                self.callback(self.total_entered, self.entries_last_min)
                
            # Sleep to enforce FPS cap
            elapsed = time.time() - start
            time.sleep(max(0, 0.5 - elapsed)) # ~2 FPS for better detection

    def get_metrics(self):
        """Return the current cumulative counts and rate."""
        return {
            "total_entered": self.total_entered,
            "rate_per_min": self.entries_last_min
        }

    def stop(self):
        self._stop_event.set()
        self.join()

if __name__ == "__main__":
    from capture_manager import CaptureManager
    mgr = CaptureManager()
    mgr.start_all()
    detector = EntryDetector(mgr.get_frame)
    detector.start()
    try:
        while True:
            time.sleep(5)
            print(f"Total entered: {detector.total_entered}, rate/min: {detector.entries_last_min}")
    except KeyboardInterrupt:
        detector.stop()
        mgr.stop_all()
