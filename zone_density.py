# zone_density.py
"""
YOLOv10 based density estimation with Heatmap generation.
- Consumes frames from `capture_manager.CaptureManager` for cameras "Cam_02_Stage" and "Cam_03_Food".
- Runs YOLO to detect people and feeds bounding boxes to HeatmapTracker.
- Computes zone-based density scores.
"""
import time
import threading
import cv2
import numpy as np
from ultralytics import YOLO
from heatmap_tracker import HeatmapTracker, get_zone_grid, compute_zone_scores

MODEL_PATH = "yolov8n.pt"
model = YOLO(MODEL_PATH)

class ZoneDensityEstimator(threading.Thread):
    def __init__(self, get_frame_func, callback=None, name="zone_density"):
        super().__init__(daemon=True)
        self.get_frame = get_frame_func
        self.callback = callback
        self.name = name
        self._stop_event = threading.Event()
        self.scores = {"Cam_02_Stage": 0.0, "Cam_03_Food": 0.0}
        
        self.trackers = {}
        self.latest_overlays = {}
        self.latest_grids = {}

    def run(self) -> None:
        while not self._stop_event.is_set():
            start_time = time.time()
            for cam_id in self.scores.keys():
                frame = self.get_frame(cam_id)
                if frame is None or frame.size == 0:
                    continue
                
                h, w = frame.shape[:2]
                if cam_id not in self.trackers:
                    self.trackers[cam_id] = HeatmapTracker(w, h)
                
                # Run YOLO inference
                results = model(frame, verbose=False)
                
                detections = []
                for box in results[0].boxes:
                    if int(box.cls[0]) == 0: # person
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        detections.append((x1, y1, x2, y2))
                        
                self.trackers[cam_id].update(detections)
                
                zone_grid = get_zone_grid(detections, w, h)
                self.latest_grids[cam_id] = zone_grid
                
                scores_grid, crowded, hottest, hot_score = compute_zone_scores(zone_grid)
                
                self.scores[cam_id] = float(hot_score)
                
                overlay, alpha = self.trackers[cam_id].get_overlay()
                self.latest_overlays[cam_id] = (overlay, alpha)
                
                if self.callback:
                    self.callback(cam_id, float(hot_score))
            
            # Sleep to regulate FPS
            elapsed = time.time() - start_time
            time.sleep(max(0, 0.2 - elapsed)) # Max ~5 FPS for heatmap updates

    def get_scores(self):
        """Return the latest density scores."""
        return self.scores

    def get_overlay(self, cam_id):
        return self.latest_overlays.get(cam_id, None)

    def get_grid(self, cam_id):
        return self.latest_grids.get(cam_id, None)

    def stop(self):
        self._stop_event.set()
        self.join()

if __name__ == "__main__":
    from capture_manager import CaptureManager
    mgr = CaptureManager()
    mgr.start_all()
    estimator = ZoneDensityEstimator(mgr.get_frame)
    estimator.start()
    try:
        while True:
            time.sleep(5)
            print(f"Density scores: {estimator.scores}")
    except KeyboardInterrupt:
        estimator.stop()
        mgr.stop_all()
