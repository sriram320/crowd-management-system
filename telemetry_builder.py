# telemetry_builder.py
"""
JSON telemetry builder for Phase 1.
- Consumes outputs from `entry_detector` (total_entered, rate_per_min) and `zone_density` (density scores).
- Produces a unified JSON payload matching the schema defined in the implementation plan.
- Includes ISO‑8601 timestamp and camera identifiers.
- Provides a `build_payload()` function that returns a Python dict ready for serialization.
"""
import datetime

def build_payload(entry_metrics, zone_metrics):
    """Construct the telemetry payload.

    Args:
        entry_metrics (dict): ``{"total_entered": int, "rate_per_min": int}``
        zone_metrics (dict): ``{"Cam_02_Stage": float, "Cam_03_Food": float}``

    Returns:
        dict: Payload matching the implementation‑plan schema.
    """
    timestamp = datetime.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
    payload = {
        "timestamp": timestamp,
        "entry_telemetry": {
            "camera_id": "Cam_01_Entry",
            "total_entered": entry_metrics.get("total_entered", 0),
            "rate_per_min": entry_metrics.get("rate_per_min", 0),
        },
        "zone_telemetry": [
            {
                "camera_id": "Cam_02_Stage",
                "density_score": zone_metrics.get("Cam_02_Stage", 0.0),
            },
            {
                "camera_id": "Cam_03_Food",
                "density_score": zone_metrics.get("Cam_03_Food", 0.0),
            },
        ],
    }
    return payload

if __name__ == "__main__":
    # Simple demo
    entry = {"total_entered": 42, "rate_per_min": 5}
    zones = {"Cam_02_Stage": 0.73, "Cam_03_Food": 0.41}
    import json
    print(json.dumps(build_payload(entry, zones), indent=2))
