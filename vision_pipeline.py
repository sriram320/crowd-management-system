# vision_pipeline.py
"""
Main orchestration script for Phase 1 - Perception (Vision AI).
"""
import time
import cv2
import yaml
from capture_manager import CaptureManager
from entry_detector import EntryDetector
from zone_density import ZoneDensityEstimator
from telemetry_builder import build_payload
from data_transmitter import send_payload

def main():
    # 1. Initialize components
    print("[Pipeline] Initializing CaptureManager...")
    cap_mgr = CaptureManager("camera_config.yaml")
    
    # 2. Start capture threads
    print("[Pipeline] Starting capture threads...")
    cap_mgr.start_all()
    
    # 3. Initialize EntryDetector thread
    print("[Pipeline] Initializing EntryDetector...")
    entry_det = EntryDetector(cap_mgr.get_frame)
    entry_det.start()
    
    # 4. Initialize ZoneDensityEstimator thread
    print("[Pipeline] Initializing ZoneDensityEstimator...")
    zone_est = ZoneDensityEstimator(cap_mgr.get_frame)
    zone_est.start()
    
    last_push_time = 0
    push_interval = 3 

    print("[Pipeline] Entering main loop. Press 'q' to quit.")
    try:
        while True:
            # A. Get latest metrics from threads
            entry_metrics = entry_det.get_metrics()
            all_zone_scores = zone_est.get_scores()
            
            # B. Show live feeds
            frame_entry = cap_mgr.get_frame("Cam_01_Entry")
            if frame_entry is not None and frame_entry.size > 0:
                cv2.imshow("Entry Camera (Live)", frame_entry)

            frame_stage = cap_mgr.get_frame("Cam_02_Stage")
            if frame_stage is not None and frame_stage.size > 0:
                cv2.imshow("Cam_02_Stage", frame_stage)

            frame_food = cap_mgr.get_frame("Cam_03_Food")
            if frame_food is not None and frame_food.size > 0:
                cv2.imshow("Cam_03_Food", frame_food)

            # C. Telemetry Push
            current_time = time.time()
            if current_time - last_push_time >= push_interval:
                # Telemetry builder expects a dict for zones, not a list of dicts
                payload = build_payload(entry_metrics, all_zone_scores)
                print(f"[Pipeline] Pushing telemetry: {payload}")
                send_payload(payload)
                last_push_time = current_time

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
    except KeyboardInterrupt:
        print("[Pipeline] Interrupted.")
    except Exception as e:
        print(f"[Pipeline] Critical Error: {e}")
    finally:
        print("[Pipeline] Cleaning up...")
        entry_det.stop()
        zone_est.stop()
        cap_mgr.stop_all()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
