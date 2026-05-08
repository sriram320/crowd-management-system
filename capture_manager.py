# capture_manager.py
"""
Multi‑threaded capture manager for three camera sources.
- One live webcam (USB) and two dummy video files or synthetic feeds.
- Each camera runs in its own thread and pushes decoded frames into a thread‑safe queue.
- Provides a simple API to retrieve the latest frame for downstream processing.
"""
import threading
import queue
import cv2
from pathlib import Path

class CameraCapture(threading.Thread):
    def __init__(self, source: str, frame_queue: queue.Queue, name: str = "camera"):
        super().__init__(daemon=True)
        self.source = source
        self.name = name
        self.frame_queue = frame_queue
        self.latest_frame = None
        self.lock = threading.Lock()
        
        # Check if source is a digit (webcam index) or a valid path
        is_webcam = str(source).isdigit()
        if not is_webcam and not Path(source).exists():
            print(f"[{self.name}] Warning: Source {source} not found. Camera will not start.")
            self.cap = None
        else:
            self.cap = cv2.VideoCapture(int(source) if is_webcam else source)
            if not self.cap.isOpened():
                print(f"[{self.name}] Error: Unable to open source {source}")
                self.cap = None
        
        self.stopped = threading.Event()
        self.looped = False

    def run(self) -> None:
        if self.cap is None:
            return
        while not self.stopped.is_set():
            ret, frame = self.cap.read()
            if not ret:
                # Restart dummy feed if it reaches EOF
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            # Update latest frame
            with self.lock:
                self.latest_frame = frame.copy()
            
            # Put frame into queue (non‑blocking, drop if full)
            try:
                self.frame_queue.put_nowait(frame)
            except queue.Full:
                pass

    def stop(self) -> None:
        self.stopped.set()
        self.cap.release()

class CaptureManager:
    def __init__(self, config_path: str = "camera_config.yaml"):
        import yaml
        with open(config_path, "r") as f:
            cfg = yaml.safe_load(f)
        self.queues = {}
        self.captures = []
        for cam in cfg.get("cameras", []):
            q = queue.Queue(maxsize=10)
            self.queues[cam["id"]] = q
            capture = CameraCapture(source=cam["source"], frame_queue=q, name=cam["id"])
            self.captures.append(capture)

    def start_all(self) -> None:
        for cap in self.captures:
            cap.start()

    def stop_all(self) -> None:
        for cap in self.captures:
            cap.stop()
        for cap in self.captures:
            cap.join()

    def get_frame(self, cam_id: str):
        for cap in self.captures:
            if cap.name == cam_id:
                with cap.lock:
                    return cap.latest_frame
        return None

if __name__ == "__main__":
    mgr = CaptureManager()
    mgr.start_all()
    try:
        while True:
            # Example usage: fetch frame from Cam_01_Entry
            frame = mgr.get_frame("Cam_01_Entry")
            if frame is not None:
                cv2.imshow("Cam_01_Entry", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        mgr.stop_all()
        cv2.destroyAllWindows()
