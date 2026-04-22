# run_pipeline.py
"""Utility script to start the Vision Layer (webcam feed + telemetry) together.
It creates the WebcamFeedHandler and VideoPlaybackFeeds (optional) and starts the
TelemetryCompiler which pushes data to the FastAPI ingestion endpoint.
"""

import threading
import time
from vision_modules.webcam_feed_handler import WebcamFeedHandler
from vision_modules.video_playback_feeds import VideoPlaybackFeeds
from vision_modules.telemetry_compiler import TelemetryCompiler
from vision_modules.video_feed_handler import VideoFeedHandler
import numpy as np
import server
import uvicorn

def restart_frontend():
    """Attempt to start the frontend server in the background."""
    import subprocess
    import os
    # We use a detached process to avoid blocking
    try:
        subprocess.Popen(["npm", "run", "dev"], cwd=os.path.join(os.getcwd(), "client"), shell=True)
        print("[Pipeline] Frontend restart triggered.")
    except Exception as e:
        print(f"[Pipeline] Failed to trigger frontend restart: {e}")

def run_api_server():
    """Run the FastAPI server in a thread."""
    uvicorn.run(server.app, host="127.0.0.1", port=8000, log_level="info")


def main():
    # Start webcam feed (uses default webcam 0)
    webcam = WebcamFeedHandler(line_x=320, fps=1)
    webcam.start()

    # Start stage video feed with YOLO detection
    stage_feed = VideoFeedHandler(
        video_path=r"C:\Users\srira\Desktop\MINI-PROJECT\videos\entry_gate.mp4",
        name="stage",
        fps=30,
    )
    stage_feed.start()

    # Optional video playback feeds – you can provide paths to sample videos if you have them.
    # For a pure webcam demo we still instantiate the class with dummy paths.
    video_feeds = VideoPlaybackFeeds(
        video_path_cam02="videos/stage_feed.mp4",
        video_path_cam03="videos/food_feed.mp4",
        fps=30,
    )
    video_feeds.start()

    # Start telemetry compiler – it will POST every 3 seconds to FastAPI.
    compiler = TelemetryCompiler(webcam_handler=webcam, video_feeds=video_feeds)
    compiler.start()

    # Register handlers for FastAPI streaming endpoints
    server.webcam_handler = webcam
    server.stage_handler = stage_feed

    # Start FastAPI server in a background thread
    server_thread = threading.Thread(target=run_api_server, daemon=True)
    server_thread.start()
    print("[Pipeline] FastAPI server started on http://127.0.0.1:8000")

    # Optional: try to jumpstart the frontend
    restart_frontend()


    print("[Pipeline] All components started. Live streams available on the React Dashboard!")
    print("[Pipeline] Press Ctrl+C in terminal to stop.")
    
    try:
        while True:
            time.sleep(1)
                
    except KeyboardInterrupt:
        print("[Pipeline] Interrupt received. Shutting down...")
    except Exception as e:
        print(f"[Pipeline] Error: {e}")
    finally:
        print("[Pipeline] Cleaning up resources...")
        compiler.stop()
        webcam.stop()
        stage_feed.stop()
        video_feeds.stop()

        print("[Pipeline] Pipeline stopped.")


if __name__ == "__main__":
    main()
