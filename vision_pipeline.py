# vision_pipeline.py
"""
Main orchestration script for Phase 1 - Perception (Vision AI).
Integrated multi-camera tracking and auto-reset on loop.
"""
import time
import os
import cv2
import yaml
from capture_manager import CaptureManager
from entry_detector import EntryDetector
from zone_density import ZoneDensityEstimator
from telemetry_builder import build_payload
from data_transmitter import send_payload
import threading
from sentinel_alerts import check_and_alert
import server
import uvicorn

def run_api_server():
    uvicorn.run(server.app, host="0.0.0.0", port=8000, log_level="info")

def main():
    print("[Pipeline] Initializing CaptureManager...")
    cap_mgr = CaptureManager("camera_config.yaml")
    cap_mgr.start_all()
    
    # Initialize Detectors for each camera
    print("[Pipeline] Initializing EntryDetectors for all zones...")
    detectors = {
        "Cam_01_Entry": EntryDetector(cap_mgr.get_frame, "Cam_01_Entry", line_y=420),
        "Cam_02_Stage": EntryDetector(cap_mgr.get_frame, "Cam_02_Stage", line_y=420),
        "Cam_03_Food":  EntryDetector(cap_mgr.get_frame, "Cam_03_Food",  line_y=460)
    }
    for det in detectors.values():
        det.start()
    
    # Still use ZoneDensityEstimator for the 3D heatmap data
    zone_est = ZoneDensityEstimator(cap_mgr.get_frame)
    zone_est.start()
    
    
    # Link to Server with dynamic lambdas to ensure annotated frames are used when available
    server.detectors = detectors
    server.webcam_handler = type('obj', (object,), {
        'get_latest_frame': lambda: detectors["Cam_01_Entry"].annotated_frame if detectors["Cam_01_Entry"].annotated_frame is not None else cap_mgr.get_frame("Cam_01_Entry"),
        'get_total_entered': lambda: detectors["Cam_01_Entry"].total_entered,
        'get_rate': lambda: detectors["Cam_01_Entry"].entries_last_min
    })
    
    server.stage_handler = type('obj', (object,), {
        'get_latest_raw': lambda: detectors["Cam_02_Stage"].annotated_frame if detectors["Cam_02_Stage"].annotated_frame is not None else cap_mgr.get_frame("Cam_02_Stage"),
        'get_count': lambda: detectors["Cam_02_Stage"].total_entered
    })
    
    server.food_handler = type('obj', (object,), {
        'get_latest_frames': lambda: (None, detectors["Cam_03_Food"].annotated_frame if detectors["Cam_03_Food"].annotated_frame is not None else cap_mgr.get_frame("Cam_03_Food")),
        'get_count': lambda: detectors["Cam_03_Food"].total_entered
    })
    
    # Override server's count logic to use the tracking detectors instead of density estimator
    server.zone_estimator = zone_est # Still needed for heatmap overlays if used
    
    print("[Pipeline] Starting API server...")
    threading.Thread(target=run_api_server, daemon=True).start()
    
    last_push_time = 0
    push_interval = 3 

    print("[Pipeline] Entering main loop. Press 'q' to quit.")
    try:
        while True:
            # Alerts & Telemetry
            current_counts = {id: det.total_entered for id, det in detectors.items()}
            check_and_alert(current_counts)
            
            # Telemetry Push
            current_time = time.time()
            if current_time - last_push_time >= push_interval:
                all_zone_scores = zone_est.get_scores()
                entry_metrics = {"total_entered": detectors["Cam_01_Entry"].total_entered, "rate_per_min": detectors["Cam_01_Entry"].entries_last_min}
                payload = build_payload(entry_metrics, all_zone_scores)
                send_payload(payload)
                last_push_time = current_time

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            time.sleep(0.01)
                
    except Exception as e:
        print(f"[Pipeline] Error: {e}")
    finally:
        for det in detectors.values(): det.stop()
        zone_est.stop()
        cap_mgr.stop_all()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
