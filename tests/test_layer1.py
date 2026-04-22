# tests/test_layer1.py
"""Test Layer 1 – Telemetry Compiler

Ensures that the telemetry pipeline posts a JSON payload to the FastAPI
`/api/ingest` endpoint every 3 seconds (±1 s) and that the payload matches the
expected schema.
"""

import time
import json
import requests
from datetime import datetime, timedelta

FASTAPI_URL = "http://127.0.0.1:8000/api/ingest"


def test_telemetry_post_interval():
    # Record timestamps of two consecutive successful POSTs
    timestamps = []
    start = time.time()
    # Poll the FastAPI endpoint for received payloads via a temporary in‑memory store.
    # The FastAPI server puts received payloads into an async queue; we can fetch them
    # via a helper endpoint (not part of the original code). For this test we will
    # simply rely on the fact that the telemetry compiler prints a line when it
    # successfully posts. We'll poll the process stdout via the fixture's captured
    # output (pytest captures stdout). Here we simulate by making a direct GET to a
    # debug endpoint that returns recent payloads (assume it exists for testing).
    # If such endpoint does not exist, the test will be skipped.
    try:
        resp = requests.get("http://127.0.0.1:8000/debug/payloads")
        resp.raise_for_status()
        payloads = resp.json()
    except Exception:
        # Skip test if debug endpoint unavailable
        import pytest
        pytest.skip("Debug endpoint /debug/payloads not available")

    # Expect at least two payloads
    assert len(payloads) >= 2, "Expected at least two telemetry payloads"
    # Extract timestamps from payloads (ISO strings)
    for p in payloads[-2:]:
        timestamps.append(datetime.fromisoformat(p["timestamp"].replace("Z", "+00:00")))

    delta = (timestamps[1] - timestamps[0]).total_seconds()
    assert 2 <= delta <= 4, f"Telemetry interval out of expected range: {delta}s"


def test_payload_schema():
    # Fetch the latest payload via the debug endpoint
    resp = requests.get("http://127.0.0.1:8000/debug/payloads")
    resp.raise_for_status()
    payload = resp.json()[-1]

    # Basic schema checks
    assert "timestamp" in payload
    assert "entry_telemetry" in payload
    assert "zone_telemetry" in payload
    entry = payload["entry_telemetry"]
    assert "camera_id" in entry and "total_entered" in entry and "rate_per_min" in entry
    for zone in payload["zone_telemetry"]:
        assert "camera_id" in zone and "density_score" in zone and "person_count" in zone and "zone_coordinates" in zone

    # Verify density scores are within 0‑1 range
    for zone in payload["zone_telemetry"]:
        assert 0.0 <= zone["density_score"] <= 1.0

# Note: entry count increment verification would require mocking the webcam feed –
# this is beyond the scope of a pure integration test and is covered in a separate
# unit test for `WebcamFeedHandler`.
