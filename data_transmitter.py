# data_transmitter.py
"""
Synchronous data transmission module for Phase 1 demo.
Pushes telemetry JSON to Layer 2 FastAPI server using requests.
"""
import requests
import yaml
import time
from pathlib import Path

# Load configuration (nested structure)
config_path = Path(__file__).parent / "transmitter_config.yaml"
if config_path.is_file():
    full_cfg = yaml.safe_load(config_path.read_text())
    cfg = full_cfg.get("transmitter", {})
    # Flatten nested retry for easier access
    retry_cfg = cfg.get("retry", {})
    cfg["max_retries"] = retry_cfg.get("max_retries", 3)
    cfg["backoff_factor"] = retry_cfg.get("backoff_factor", 2)
else:
    # Sensible defaults
    cfg = {
        "endpoint": "http://localhost:8000/api/ingest",
        "timeout_seconds": 5,
        "max_retries": 3,
        "backoff_factor": 2,
    }

def send_payload(payload: dict) -> bool:
    """POST the telemetry payload to the configured endpoint.
    Returns True on success, False after exhausting retries.
    Uses synchronous requests for the demo pipeline simplicity.
    """
    url = cfg["endpoint"]
    retries = 0
    while retries <= cfg["max_retries"]:
        try:
            response = requests.post(url, json=payload, timeout=cfg["timeout_seconds"])
            if response.status_code == 200:
                print(f"[Transmitter] Telemetry sent successfully.")
                return True
            else:
                print(f"[Transmitter] Server error: {response.status_code} - {response.text}")
        except requests.RequestException as e:
            print(f"[Transmitter] Connection error (attempt {retries+1}/{cfg['max_retries']+1}): {e}")
        
        # Exponential back-off
        wait = cfg["backoff_factor"] * (2 ** retries)
        print(f"[Transmitter] Retrying in {wait}s...")
        time.sleep(wait)
        retries += 1
    return False

if __name__ == "__main__":
    # Demo: build a dummy payload and send it
    from telemetry_builder import build_payload
    dummy_entry = {"total_entered": 10, "rate_per_min": 2}
    dummy_zones = [{"camera_id": "Cam_02_Stage", "density_score": 0.4}, 
                   {"camera_id": "Cam_03_Food", "density_score": 0.6}]
    payload = build_payload(dummy_entry, dummy_zones)
    success = send_payload(payload)
    print("Transmission", "succeeded" if success else "failed")
