# event_state.py
"""
LangGraph state management for Phase 2.
It maintains live metrics from telemetry, provides a rolling 5‑minute history, and persists to SQLite for resilience.
"""
import sqlite3
import json
import datetime
from collections import deque
from typing import Dict, Any, List

# Simple in‑memory representation
class EventState:
    def __init__(self, db_path: str = "state.db"):
        self.db_path = db_path
        self._init_db()
        # Rolling history (timestamp, payload)
        self.history: deque[Dict[str, Any]] = deque(maxlen=300)  # approx 5 min @ 1 sec intervals
        self.current: Dict[str, Any] = {}

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS state (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                payload TEXT
            )
        """)
        conn.commit()
        conn.close()

    def _persist(self, payload: Dict[str, Any]):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute(
            "INSERT INTO state (timestamp, payload) VALUES (?, ?)",
            (payload["timestamp"], json.dumps(payload)),
        )
        conn.commit()
        conn.close()

    def update_state(self, payload: Dict[str, Any]):
        """Merge a new telemetry payload into the current state.
        Updates totals, rates, and zone densities, and stores a copy in history & DB.
        """
        # Update entry metrics
        entry = payload.get("entry_telemetry", {})
        self.current.setdefault("total_entered", 0)
        # Handle the fact that total_entered from payload might be cumulative, but currently the code adds it up
        # We'll just replace it with the latest to be safe, since it's a cumulative count from the webcam
        self.current["total_entered"] = entry.get("total_entered", self.current.get("total_entered", 0))
        self.current["rate_per_min"] = entry.get("rate_per_min", 0)
        self.current["threat_detected"] = entry.get("threat_detected", False)
        self.current["detected_items"] = entry.get("detected_items", [])

        # Update zone densities (use latest values)
        for zone in payload.get("zone_telemetry", []):
            cam_id = zone.get("camera_id")
            self.current[cam_id] = zone.get("density_score", 0.0)
        # Record timestamped snapshot
        snapshot = {
            "timestamp": payload.get("timestamp", datetime.datetime.utcnow().isoformat() + "Z"),
            "payload": payload,
        }
        self.history.append(snapshot)
        self._persist(snapshot)
        return self.current

    def get_state(self) -> Dict[str, Any]:
        """Return the latest aggregated state.
        Includes rolling history for the last 5 minutes.
        """
        return {
            "current": self.current,
            "history": list(self.history),
        }

# Helper singleton for the server/worker
_state_instance: EventState | None = None

def get_event_state() -> EventState:
    global _state_instance
    if _state_instance is None:
        _state_instance = EventState()
    return _state_instance

if __name__ == "__main__":
    # Simple demo: load a payload from a file and update state
    sample = {
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "entry_telemetry": {"camera_id": "Cam_01_Entry", "total_entered": 5, "rate_per_min": 2},
        "zone_telemetry": [
            {"camera_id": "Cam_02_Stage", "density_score": 0.45},
            {"camera_id": "Cam_03_Food", "density_score": 0.30},
        ],
    }
    st = get_event_state()
    st.update_state(sample)
    print(json.dumps(st.get_state(), indent=2))
