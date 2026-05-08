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
from zone_density import ZoneDensityEstimator
from heatmap_tracker import render_3d_heatmap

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
    server.food_handler = video_feeds

    # Initialize Zone Density Estimator (Layer 1.2)
    def get_frame_for_density(cam_id):
        if cam_id == "Cam_02_Stage":
            return stage_feed.get_latest_raw()
        elif cam_id == "Cam_03_Food":
            frames = video_feeds.get_latest_frames()
            return frames[1] if frames and frames[1] is not None else None
        return None

    zone_estimator = ZoneDensityEstimator(get_frame_for_density)
    zone_estimator.start()
    server.zone_estimator = zone_estimator

    # Start FastAPI server in a background thread
    server_thread = threading.Thread(target=run_api_server, daemon=True)
    server_thread.start()
    print("[Pipeline] FastAPI server started on http://127.0.0.1:8000")

    # Periodic task to generate 3D heatmap surface plot
    def heatmap_renderer():
        while True:
            try:
                # Combine grids from both zones for a global view
                grid2 = zone_estimator.get_grid("Cam_02_Stage")
                grid3 = zone_estimator.get_grid("Cam_03_Food")
                if grid2 is not None and grid3 is not None:
                    combined = (grid2 + grid3) / 2
                    render_3d_heatmap(combined, "heatmap_3d.png")
                elif grid2 is not None:
                    render_3d_heatmap(grid2, "heatmap_3d.png")
                elif grid3 is not None:
                    render_3d_heatmap(grid3, "heatmap_3d.png")
            except Exception as e:
                print(f"[Heatmap] Render error: {e}")
            time.sleep(5)

    renderer_thread = threading.Thread(target=heatmap_renderer, daemon=True)
    renderer_thread.start()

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
