# entry_detector.py
import time
import threading
import cv2
import numpy as np
from ultralytics import YOLO

class EntryDetector(threading.Thread):
    def __init__(self, get_frame_func, cam_id="Cam_01_Entry", line_y=450, callback=None):
        super().__init__(daemon=True)
        self.get_frame = get_frame_func
        self.cam_id = cam_id
        self.line_y = line_y
        self.callback = callback
        
        self.total_entered = 0
        self.entries_last_min = 0
        self._stop_event = threading.Event()
        self.track_history = {} # id -> (last_y, last_seen_time)
        self.annotated_frame = None
        self.lock = threading.Lock()
        
        # Rate calculation
        self._recent_entries = []
        
        # Initialize YOLO
        print(f"[Detector {self.cam_id}] Loading YOLO model...")
        self.model = YOLO("yolov8n.pt")
        
    def reset_counts(self):
        with self.lock:
            self.total_entered = 0
            self.entries_last_min = 0
            self.track_history.clear()
            self._recent_entries.clear()

    def run(self) -> None:
        print(f"[Detector {self.cam_id}] AI Loop Started.")
        while not self._stop_event.is_set():
            frame = self.get_frame(self.cam_id)
            if frame is None:
                time.sleep(0.05)
                continue
            
            # Perform detection & tracking
            results = self.model.track(frame, persist=True, verbose=False)
            
            # Get annotated frame from YOLO
            out_frame = results[0].plot()
            
            # Draw crossing line and diagnostic text
            cv2.line(out_frame, (0, self.line_y), (out_frame.shape[1], self.line_y), (0, 0, 255), 3)
            cv2.putText(out_frame, f"TRACKING LINE ({self.cam_id})", (10, self.line_y - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            cv2.putText(out_frame, f"TOTAL: {self.total_entered}", (10, 60), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(out_frame, "AI ACTIVE", (10, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            current_frame_tracks = []
            if results[0].boxes.id is not None:
                boxes = results[0].boxes.xyxy.cpu().numpy()
                ids = results[0].boxes.id.cpu().numpy().astype(int)
                clss = results[0].boxes.cls.cpu().numpy()
                
                for box, obj_id, cls in zip(boxes, ids, clss):
                    if int(cls) == 0: # Person
                        # Use centroid (cy) for more stability across frames
                        y1, y2 = int(box[1]), int(box[3])
                        cy = (y1 + y2) // 2
                        current_frame_tracks.append((obj_id, cy))
            
            # Crossing Logic
            with self.lock:
                now = time.time()
                for obj_id, current_y in current_frame_tracks:
                    if obj_id in self.track_history:
                        prev_y, _ = self.track_history[obj_id]
                        
                        # Use a small buffer (5 pixels) to avoid noise-triggering
                        # Crossing check (Bidirectional)
                        if (prev_y < self.line_y and current_y >= self.line_y) or \
                           (prev_y > self.line_y and current_y <= self.line_y):
                            self.total_entered += 1
                            self._recent_entries.append(now)
                            print(f"[Detector {self.cam_id}] PERSON CROSSED! Total: {self.total_entered}")
                    
                    # Update history with current time
                    self.track_history[obj_id] = (current_y, now)

                # Rate calculation (last 60s)
                self._recent_entries = [t for t in self._recent_entries if now - t <= 60]
                self.entries_last_min = len(self._recent_entries)

                # History management: Only remove IDs not seen for more than 10 seconds
                # This prevents the 'clearing all' bug that killed detection
                if len(self.track_history) > 100:
                    self.track_history = {k: v for k, v in self.track_history.items() if now - v[1] < 10.0}

                self.annotated_frame = out_frame

            if self.callback:
                self.callback(self.total_entered, self.entries_last_min)
            
            time.sleep(0.01)

    def stop(self):
        self._stop_event.set()
