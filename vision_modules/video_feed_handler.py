# vision_modules/video_feed_handler.py
"""VideoFeedHandler – reads a video file, runs YOLO‑v10n person detection,
 draws bounding boxes, and keeps the latest annotated frame + count.
"""

import cv2
import threading
import time
from ultralytics import YOLO
from typing import Tuple

class VideoFeedHandler(threading.Thread):
    def __init__(self, video_path: str, name: str = "stage", fps: int = 30):
        super().__init__(daemon=True)
        self.video_path = video_path
        self.name = name
        self.fps = fps
        self.cap = cv2.VideoCapture(self.video_path)
        self.model = YOLO("yolov10n.pt")  # auto‑download if missing
        self._stop_event = threading.Event()
        self.lock = threading.Lock()
        self.frame: Tuple[bytes, int] | None = None  # (jpeg bytes, count)
        self.raw_frame = None
        self.total_detected = 0

    def run(self) -> None:
        while not self._stop_event.is_set():
            ret, frame = self.cap.read()
            if not ret:
                # loop the video
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue

            # YOLO inference and Tracking with BoT-SORT for ReID
            results = self.model.track(frame, classes=[0], persist=True, tracker="botsort.yaml", verbose=False)
            
            # Use the built-in plot() method for high-quality annotations (includes IDs and trails)
            annotated_frame = results[0].plot()

            
            # Get detection count
            detections_count = len(results[0].boxes)
            self.total_detected = max(self.total_detected, detections_count)

            # overlay count on the frame if needed (plot() usually does labels)
            cv2.putText(
                annotated_frame,
                f"{self.name.title()} Count: {detections_count}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255),
                2,
            )

            # store raw frame and jpeg bytes
            with self.lock:
                self.raw_frame = annotated_frame
                _, jpeg = cv2.imencode(".jpg", annotated_frame)
                self.frame = (jpeg.tobytes(), detections_count)


            time.sleep(1 / self.fps)

        self.cap.release()

    def stop(self) -> None:
        self._stop_event.set()
        self.join()

    def get_latest(self) -> Tuple[bytes, int] | None:
        """Return the most‑recent JPEG bytes and the detection count."""
        with self.lock:
            return self.frame

    def get_latest_raw(self):
        """Return the most‑recent raw annotated frame."""
        with self.lock:
            return self.raw_frame
