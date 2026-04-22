# tests/conftest.py
"""Test fixtures for Project Sentinel end‑to‑end suite.

- Starts FastAPI ingestion server (uvicorn) on port 8000.
- Starts Node.js webhook + Socket.io server on port 3000.
- Starts the telemetry pipeline (`run_pipeline.py`).
- Provides helper to wait for a TCP port to become reachable.
- Tears down all subprocesses after the test session.
"""

import subprocess
import time
import socket
import os
import signal
import pytest

# ----------------------------------------------------------------------
# Helper to wait for a TCP port to be open
# ----------------------------------------------------------------------
def wait_for_port(host: str, port: int, timeout: int = 10) -> bool:
    """Block until ``host:port`` accepts a connection or timeout expires."""
    start = time.time()
    while time.time() - start < timeout:
        try:
            with socket.create_connection((host, port), timeout=1):
                return True
        except OSError:
            time.sleep(0.2)
    return False

# ----------------------------------------------------------------------
# FastAPI server fixture
# ----------------------------------------------------------------------
@pytest.fixture(scope="session", autouse=True)
def fastapi_server():
    """Start uvicorn server for ``server.py``.
    The server runs in a background process; we wait for port 8000 to be ready.
    """
    cwd = os.path.abspath("c:/Users/srira/Desktop/MINI-PROJECT")
    proc = subprocess.Popen(
        ["uvicorn", "server:app", "--port", "8000"],
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
    )
    if not wait_for_port("127.0.0.1", 8000, timeout=15):
        proc.terminate()
        raise RuntimeError("FastAPI server failed to start")
    yield proc
    # Teardown
    if proc.poll() is None:
        proc.send_signal(signal.SIGINT if os.name != "nt" else signal.CTRL_BREAK_EVENT)
        proc.wait(timeout=5)

# ----------------------------------------------------------------------
# Node.js webhook server fixture
# ----------------------------------------------------------------------
@pytest.fixture(scope="session", autouse=True)
def node_webhook_server():
    """Start the Express + Socket.io webhook server (backend/webhook_server.js)."""
    cwd = os.path.abspath("c:/Users/srira/Desktop/MINI-PROJECT")
    proc = subprocess.Popen(
        ["node", "backend/webhook_server.js"],
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
    )
    if not wait_for_port("127.0.0.1", 3000, timeout=15):
        proc.terminate()
        raise RuntimeError("Node webhook server failed to start")
    yield proc
    if proc.poll() is None:
        proc.send_signal(signal.SIGINT if os.name != "nt" else signal.CTRL_BREAK_EVENT)
        proc.wait(timeout=5)

# ----------------------------------------------------------------------
# Telemetry pipeline fixture
# ----------------------------------------------------------------------
@pytest.fixture(scope="session", autouse=True)
def telemetry_pipeline():
    """Start the Python telemetry pipeline (`run_pipeline.py`)."""
    cwd = os.path.abspath("c:/Users/srira/Desktop/MINI-PROJECT")
    proc = subprocess.Popen(
        ["python", "run_pipeline.py"],
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
    )
    # Give it a few seconds to initialise; the FastAPI server will already be up.
    time.sleep(3)
    yield proc
    if proc.poll() is None:
        proc.send_signal(signal.SIGINT if os.name != "nt" else signal.CTRL_BREAK_EVENT)
        proc.wait(timeout=5)
