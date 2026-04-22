# layer1_simulation.py
"""
Simulate Layer 1 Perception (Vision AI) data generation.
Sends JSON telemetry to the Layer 2 ingestion server every 3 seconds.
Used for demonstrating the end-to-end Project Sentinel pipeline.
"""
import time
import json
import random
import requests
from datetime import datetime

# Layer 2 endpoint
INGEST_URL = "http://localhost:8000/api/ingest"

# State variables for simulation
total_entered = 0
start_time = time.time()

def get_iso_timestamp():
    return datetime.utcnow().isoformat() + "Z"

def simulate_sensing_loop():
    global total_entered
    print(f"Layer 1 Simulation started. Sending data to {INGEST_URL}...")
    
    try:
        while True:
            # 1. Simulate Entry detections (Cam_01_Entry)
            new_entries = random.randint(0, 5)
            total_entered += new_entries
            rate_per_min = int(new_entries * (60/3)) # extrapolated for 3s interval
            
            entry_telemetry = {
                "camera_id": "Cam_01_Entry",
                "total_entered": total_entered,
                "rate_per_min": random.randint(140, 220) # Simulate a variety of rates (breaching 200 threshold)
            }
            
            # 2. Simulate Zone Density (Cam_02_Stage, Cam_03_Food)
            # Use a sine wave to simulate periodic crowd density
            elapsed = time.time() - start_time
            stage_density = 0.5 + 0.4 * (0.5 + 0.5 * (elapsed / 60)) # Slowly oscillates
            food_density = 0.3 + 0.2 * (0.5 + 0.5 * (elapsed / 90))
            
            # Add some noise
            stage_density = max(0.0, min(1.0, stage_density + random.uniform(-0.05, 0.05)))
            food_density = max(0.0, min(1.0, food_density + random.uniform(-0.05, 0.05)))
            
            zone_telemetry = [
                {"camera_id": "Cam_02_Stage", "density_score": stage_density},
                {"camera_id": "Cam_03_Food", "density_score": food_density}
            ]
            
            # 3. Build Payload
            payload = {
                "timestamp": get_iso_timestamp(),
                "entry_telemetry": entry_telemetry,
                "zone_telemetry": zone_telemetry
            }
            
            # 4. Transmit to Layer 2
            try:
                response = requests.post(INGEST_URL, json=payload, timeout=2)
                if response.status_code == 200:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] Telemetry pushed successfully.")
                else:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] Push failed (status={response.status_code}): {response.text}")
            except Exception as e:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Connection error: {e}")
            
            # 5. Wait 3 seconds
            time.sleep(3)
            
    except KeyboardInterrupt:
        print("Simulation stopped.")

if __name__ == "__main__":
    simulate_sensing_loop()
