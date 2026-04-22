# tests/test_rate_limiting.py
"""Test rate‑limiting logic for alerts.

When an alert is generated for a high‑density zone, the system should not emit
subsequent alerts for the same zone within a cooldown period (e.g., 30 seconds).
This test triggers two high‑density telemetry payloads in quick succession and
verifies that only one `task_alert` event is received via Socket.io.
"""

import time
import socketio
import requests

WEBHOOK_URL = "http://127.0.0.1:3000"
STATUS_URL = f"{WEBHOOK_URL}/status"

def wait_for_socketio(port: int, timeout: int = 10) -> bool:
    start = time.time()
    while time.time() - start < timeout:
        try:
            s = socketio.Client()
            s.connect(f"http://127.0.0.1:{port}")
            s.disconnect()
            return True
        except Exception:
            time.sleep(0.5)
    return False

def test_alert_rate_limiting():
    assert wait_for_socketio(3000), "Socket.io server not reachable"

    client = socketio.Client()
    alerts = []

    @client.event
    def connect():
        pass

    @client.on('task_alert')
    def on_task_alert(data):
        alerts.append(data)

    client.connect('http://127.0.0.1:3000')

    # Helper to send a high‑density payload
    def send_high_density():
        payload = {
            "timestamp": "2026-03-04T00:00:00Z",
            "entry_telemetry": {"camera_id": "Cam_01_Entry", "total_entered": 0, "rate_per_min": 0},
            "zone_telemetry": [
                {"camera_id": "Cam_02_Stage", "density_score": 0.9,
                 "person_count": 120, "zone_coordinates": [[200,150,800,600]]},
                {"camera_id": "Cam_03_Food", "density_score": 0.2,
                 "person_count": 30, "zone_coordinates": [[800,150,1000,600]]}
            ]
        }
        resp = requests.post('http://127.0.0.1:8000/api/ingest', json=payload)
        assert resp.status_code == 200

    # 1️⃣ Send first high‑density telemetry (should create an alert)
    send_high_density()
    time.sleep(2)  # give a moment for processing

    # 2️⃣ Immediately send another high‑density telemetry (should be rate‑limited)
    send_high_density()
    time.sleep(2)

    # Wait up to 8 seconds for any alerts to be received
    timeout = time.time() + 8
    while time.time() < timeout and len(alerts) < 2:
        time.sleep(0.5)

    # Only one alert should have been emitted due to rate limiting
    assert len(alerts) == 1, f"Expected 1 alert, got {len(alerts)}"

    client.disconnect()
