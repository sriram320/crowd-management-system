# video_playback_feeds.py
"""
VideoPlaybackFeeds module
- Loads two pre‑recorded video files from disk.
- Each video loops continuously; the start frame is randomized on each loop to add variety.
- Generates mock density values (0.0‑1.0) and person counts (50‑500) for each camera.
- Provides `get_cam_02_metrics()` and `get_cam_03_metrics()` returning a dict:
    {
        "density": float,
        "person_count": int,
        "zone_coordinates": [(x1, y1, x2, y2), ...]  # placeholder coordinates
    }
"""

import cv2
import random
import time
import threading
from typing import Dict, List, Tuple

class VideoPlaybackFeeds(threading.Thread):
    def __init__(self, video_path_cam02: str, video_path_cam03: str, fps: int = 30):
        super().__init__(daemon=True)
        self.video_path_cam02 = video_path_cam02
        self.video_path_cam03 = video_path_cam03
        self.fps = fps
        self.cap02 = cv2.VideoCapture(self.video_path_cam02)
        self.cap03 = cv2.VideoCapture(self.video_path_cam03)
        self._stop_event = threading.Event()
        # Store latest frames (optional for visualisation)
        self.frame02 = None
        self.frame03 = None
        self.lock = threading.Lock()
        # Initialise random start positions
        self._reset_capture(self.cap02)
        self._reset_capture(self.cap03)

    def _reset_capture(self, cap: cv2.VideoCapture):
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if total_frames > 0:
            start = random.randint(0, total_frames - 1)
            cap.set(cv2.CAP_PROP_POS_FRAMES, start)

    def run(self):
        while not self._stop_event.is_set():
            ret02, frame02 = self.cap02.read()
            ret03, frame03 = self.cap03.read()
            if not ret02:
                self.cap02.release()
                self.cap02 = cv2.VideoCapture(self.video_path_cam02)
                self._reset_capture(self.cap02)
                continue
            if not ret03:
                self.cap03.release()
                self.cap03 = cv2.VideoCapture(self.video_path_cam03)
                self._reset_capture(self.cap03)
                continue
            with self.lock:
                self.frame02 = frame02
                self.frame03 = frame03
            time.sleep(1 / self.fps)
        self.cap02.release()
        self.cap03.release()

    def stop(self):
        self._stop_event.set()
        self.join()

    def _mock_metrics(self) -> Tuple[float, int, List[Tuple[int, int, int, int]]]:
        density = round(random.uniform(0.0, 1.0), 3)
        person_count = random.randint(50, 500)
        # Placeholder zone coordinates – a single rectangle covering the whole frame
        zone_coords = [(0, 0, 640, 480)]
        return density, person_count, zone_coords

    def get_cam_02_metrics(self) -> Dict:
        density, count, zones = self._mock_metrics()
        return {"density": density, "person_count": count, "zone_coordinates": zones}

    def get_cam_03_metrics(self) -> Dict:
        density, count, zones = self._mock_metrics()
        return {"density": density, "person_count": count, "zone_coordinates": zones}

    # Optional helper to retrieve latest frames for debugging/visualisation
    def get_latest_frames(self) -> Tuple:
        with self.lock:
            return self.frame02, self.frame03

if __name__ == "__main__":
    # Example usage – replace with actual video file paths
    feeds = VideoPlaybackFeeds("videos/stage_feed.mp4", "videos/food_feed.mp4")
    feeds.start()
    try:
        while True:
            time.sleep(1)
    finally:
        feeds.stop()
