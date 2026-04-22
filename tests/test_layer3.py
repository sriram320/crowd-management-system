# tests/test_layer3.py
"""Test Layer 3 – Socket.io event reception.

The test connects to the Node.js webhook server via a Socket.io client and
listens for the `task_alert` and `density_update` events that should be emitted
when the FastAPI layer posts telemetry and the LangGraph state machine creates
an alert.
"""

import time
import socketio
import requests

WEBHOOK_URL = "http://127.0.0.1:3000"
STATUS_URL = f"{WEBHOOK_URL}/status"

# Helper to wait until the Socket.io server is ready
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


def test_socketio_events():
    # Ensure the Socket.io server is up
    assert wait_for_socketio(3000), "Socket.io server not reachable"

    client = socketio.Client()
    received_alert = []
    received_density = []

    @client.event
    def connect():
        print("Socket.io client connected")

    @client.on('task_alert')
    def on_task_alert(data):
        received_alert.append(data)

    @client.on('density_update')
    def on_density_update(data):
        received_density.append(data)

    client.connect('http://127.0.0.1:3000')

    # Trigger an alert by sending a high‑density telemetry payload
    payload = {
        "timestamp": "2026-03-04T00:00:00Z",
        "entry_telemetry": {"camera_id": "Cam_01_Entry", "total_entered": 0, "rate_per_min": 0},
        "zone_telemetry": [
            {"camera_id": "Cam_02_Stage", "density_score": 0.9, "person_count": 100, "zone_coordinates": [[200,150,800,600]]},
            {"camera_id": "Cam_03_Food", "density_score": 0.2, "person_count": 20, "zone_coordinates": [[800,150,1000,600]]}
        ]
    }
    ingest_resp = requests.post('http://127.0.0.1:8000/api/ingest', json=payload)
    assert ingest_resp.status_code == 200

    # Wait a short period for events to propagate
    timeout = time.time() + 8
    while time.time() < timeout and not received_alert:
        time.sleep(0.5)

    # Verify we received a task_alert event
    assert received_alert, "Did not receive task_alert via Socket.io"
    alert = received_alert[0]
    assert alert.get('alert_id') is not None
    assert alert.get('zone') is not None

    # Verify we also receive periodic density updates (at least one)
    timeout = time.time() + 5
    while time.time() < timeout and not received_density:
        time.sleep(0.5)
    assert received_density, "Did not receive density_update via Socket.io"

    client.disconnect()
