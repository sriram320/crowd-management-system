# zone_density.py
"""
Mock CSRNet density estimation for stage and food area cameras.
- Consumes frames from `capture_manager.CaptureManager` for cameras "Cam_02_Stage" and "Cam_03_Food".
- For demo purposes generates a pseudo‑random density score between 0.0 and 1.0 that varies over time.
- Optionally can be swapped with a real CSRNet model when GPU resources become available.
"""
import time
import threading
import math
import random
from typing import Callable

class ZoneDensityEstimator(threading.Thread):
    def __init__(self, get_frame_func: Callable[[str], any], callback: Callable[[str, float], None] = None, name: str = "zone_density"):
        super().__init__(daemon=True)
        self.get_frame = get_frame_func
        self.callback = callback
        self.name = name
        self._stop_event = threading.Event()
        self.scores = {"Cam_02_Stage": 0.0, "Cam_03_Food": 0.0}
        # Simple sinusoidal pattern to simulate realistic crowd ebb and flow
        self.start_time = time.time()

    def run(self) -> None:
        while not self._stop_event.is_set():
            now = time.time() - self.start_time
            for cam_id in self.scores.keys():
                # Retrieve frame (unused in mock, but kept for future real model integration)
                _ = self.get_frame(cam_id)
                # Simulate density with a sine wave + noise
                base = (1 + math.sin(now / 30.0)) / 2  # 0‑1 over ~2‑minute period
                noise = random.uniform(-0.1, 0.1)
                score = max(0.0, min(1.0, base + noise))
                self.scores[cam_id] = score
                if self.callback:
                    self.callback(cam_id, score)
            time.sleep(2)  # update every 2 seconds

    def get_scores(self):
        """Return the latest simulated density scores."""
        return self.scores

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
