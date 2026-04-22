# tests/performance_test.py
"""Performance test for end‑to‑end latency.

The test measures the time from sending a telemetry payload to the moment an
`task_alert` event is received via Socket.io. It asserts that the total round‑trip
latency is below a configurable threshold (default 5 seconds).
"""

import time
import socketio
import requests

FASTAPI_URL = "http://127.0.0.1:8000/api/ingest"
WEBHOOK_URL = "http://127.0.0.1:3000"

# Configurable latency threshold (seconds)
LATENCY_THRESHOLD = 5.0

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

def test_end_to_end_latency():
    assert wait_for_socketio(3000), "Socket.io server not reachable"

    client = socketio.Client()
    alert_received = []

    @client.event
    def connect():
        pass

    @client.on('task_alert')
    def on_task_alert(data):
        alert_received.append((data, time.time()))

    client.connect('http://127.0.0.1:3000')

    start_time = time.time()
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
    resp = requests.post(FASTAPI_URL, json=payload)
    assert resp.status_code == 200

    # Wait for alert (max 10 s)
    timeout = time.time() + 10
    while time.time() < timeout and not alert_received:
        time.sleep(0.2)

    assert alert_received, "Did not receive task_alert within timeout"
    _, alert_time = alert_received[0]
    latency = alert_time - start_time
    assert latency <= LATENCY_THRESHOLD, f"Latency {latency:.2f}s exceeds threshold {LATENCY_THRESHOLD}s"

    client.disconnect()
