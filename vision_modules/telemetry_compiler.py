# telemetry_compiler.py
"""
TelemetryCompiler & Pusher module
- Runs in a background thread.
- Every `interval` seconds (default 3) it aggregates metrics from:
    * `WebcamFeedHandler` – total persons entered.
    * `VideoPlaybackFeeds` – mock density, person count, zone coordinates for two cameras.
- Builds a JSON payload matching the existing telemetry schema.
- Sends the payload via HTTP POST to http://127.0.0.1:8000/ingest.
- Implements retry logic with up to 3 attempts and exponential back‑off (1, 2, 4 s).
- Uses ISO‑8601 timestamps.
"""

import threading
import time
import datetime
import json
import requests
from typing import Dict

# Import the two modules we created earlier. Adjust import paths if the package layout changes.
from vision_modules.webcam_feed_handler import WebcamFeedHandler
from vision_modules.video_playback_feeds import VideoPlaybackFeeds

class TelemetryCompiler(threading.Thread):
    """Background thread that compiles telemetry and pushes it to the ingestion endpoint."""

    def __init__(self,
                 webcam_handler: WebcamFeedHandler,
                 video_feeds: VideoPlaybackFeeds,
                 endpoint: str = "http://127.0.0.1:8000/api/ingest",
                 interval: int = 3):
        super().__init__(daemon=True)
        self.webcam_handler = webcam_handler
        self.video_feeds = video_feeds
        self.endpoint = endpoint
        self.interval = interval
        self._stop_event = threading.Event()

    def _build_payload(self) -> Dict:
        """Construct the telemetry payload.

        The payload mirrors the structure used by ``telemetry_builder.build_payload``:
        {
            "timestamp": "2026-03-04T00:00:00Z",
            "entry_telemetry": {
                "camera_id": "Cam_01_Entry",
                "total_entered": int,
                "rate_per_min": 0  # not calculated in this demo
            },
            "zone_telemetry": [
                {"camera_id": "Cam_02_Stage", "density_score": float, "person_count": int, "zone_coordinates": [...]},
                {"camera_id": "Cam_03_Food", "density_score": float, "person_count": int, "zone_coordinates": [...]}
            ]
        }
        """
        timestamp = datetime.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
        entry_total = self.webcam_handler.get_total_entered()
        
        # Pull threat detection info if the handler supports it, else default
        threat_detected = getattr(self.webcam_handler, 'threat_detected', False)
        detected_items = getattr(self.webcam_handler, 'detected_items', [])
        
        entry_payload = {
            "camera_id": "Cam_01_Entry",
            "total_entered": entry_total,
            "rate_per_min": 0,
            "threat_detected": threat_detected,
            "detected_items": detected_items
        }

        cam02 = self.video_feeds.get_cam_02_metrics()
        cam03 = self.video_feeds.get_cam_03_metrics()
        zone_payload = [
            {
                "camera_id": "Cam_02_Stage",
                "density_score": cam02["density"],
                "person_count": cam02["person_count"],
                "zone_coordinates": cam02["zone_coordinates"]
            },
            {
                "camera_id": "Cam_03_Food",
                "density_score": cam03["density"],
                "person_count": cam03["person_count"],
                "zone_coordinates": cam03["zone_coordinates"]
            }
        ]
        payload = {
            "timestamp": timestamp,
            "entry_telemetry": entry_payload,
            "zone_telemetry": zone_payload
        }
        return payload

    def _post_payload(self, payload: Dict) -> bool:
        """POST the payload with retry logic.
        Returns ``True`` on success, ``False`` otherwise.
        """
        attempts = 0
        backoff = 1  # seconds
        while attempts < 3:
            try:
                response = requests.post(self.endpoint, json=payload, timeout=5)
                if response.status_code == 200:
                    print(f"[Telemetry] Successfully posted payload at {payload['timestamp']}")
                    return True
                else:
                    print(f"[Telemetry] Unexpected status {response.status_code}: {response.text}")
            except Exception as e:
                print(f"[Telemetry] POST attempt {attempts + 1} failed: {e}")
            attempts += 1
            time.sleep(backoff)
            backoff *= 2  # exponential back‑off
        print("[Telemetry] All retry attempts failed.")
        return False

    def run(self):
        while not self._stop_event.is_set():
            payload = self._build_payload()
            self._post_payload(payload)
            time.sleep(self.interval)

    def stop(self):
        self._stop_event.set()
        self.join()

# ---------------------------------------------------------------------------
# Example usage (uncomment for quick manual testing)
# ---------------------------------------------------------------------------
# if __name__ == "__main__":
#     webcam = WebcamFeedHandler()
#     feeds = VideoPlaybackFeeds("videos/stage_feed.mp4", "videos/food_feed.mp4")
#     webcam.start()
#     feeds.start()
#     compiler = TelemetryCompiler(webcam, feeds)
#     compiler.start()
#     try:
#         while True:
#             time.sleep(1)
#     except KeyboardInterrupt:
#         compiler.stop()
#         webcam.stop()
#         feeds.stop()
