# tests/test_layer2.py
"""Test Layer 2 – Rule evaluation and webhook emission.

The test sends a telemetry payload with a high density (0.9) for the Stage camera.
FastAPI should evaluate the rule, generate an alert, and POST it to the webhook
server (`/webhook`). The webhook server stores alerts in an in‑memory list and
exposes the count via the `/status` endpoint.
"""

import time
import requests

FASTAPI_URL = "http://127.0.0.1:8000/api/ingest"
WEBHOOK_STATUS_URL = "http://127.0.0.1:3000/status"


def build_high_density_payload():
    return {
        "timestamp": "2026-03-04T00:00:00Z",
        "entry_telemetry": {
            "camera_id": "Cam_01_Entry",
            "total_entered": 0,
            "rate_per_min": 0,
        },
        "zone_telemetry": [
            {
                "camera_id": "Cam_02_Stage",
                "density_score": 0.9,  # exceeds 0.85 threshold
                "person_count": 120,
                "zone_coordinates": [[200, 150, 800, 600]],
            },
            {
                "camera_id": "Cam_03_Food",
                "density_score": 0.2,
                "person_count": 30,
                "zone_coordinates": [[800, 150, 1000, 600]],
            },
        ],
    }


def test_rule_evaluation_and_webhook():
    # Record current number of active alerts
    resp = requests.get(WEBHOOK_STATUS_URL)
    resp.raise_for_status()
    start_active = resp.json().get("active_alerts", 0)

    # Send telemetry with high density
    payload = build_high_density_payload()
    ingest_resp = requests.post(FASTAPI_URL, json=payload)
    assert ingest_resp.status_code == 200

    # Poll the webhook status until an alert appears (or timeout)
    timeout = time.time() + 10  # 10 seconds max
    while time.time() < timeout:
        resp = requests.get(WEBHOOK_STATUS_URL)
        resp.raise_for_status()
        active = resp.json().get("active_alerts", 0)
        if active > start_active:
            break
        time.sleep(0.5)
    else:
        raise AssertionError("Alert was not created on webhook server within timeout")

    # Basic sanity checks on the alert count
    assert active == start_active + 1
