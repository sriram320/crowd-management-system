# webhook_dispatcher.py
"""
Webhook dispatcher for Phase 2 – receives alert dictionaries from the constraint engine
and POSTs them to the Layer 3 webhook endpoint.
Configuration is read from `webhook_config.yaml`.
"""
import yaml
import httpx
import asyncio
from typing import Dict, Any

# Default configuration – can be overridden via webhook_config.yaml
DEFAULT_CONFIG = {
    "endpoint": "http://localhost:3001/api/alert",
    "timeout_seconds": 5,
    "max_retries": 5,
    "backoff_factor": 0.5,
}

def load_config(path: str = "webhook_config.yaml") -> Dict[str, Any]:
    try:
        with open(path, "r") as f:
            cfg = yaml.safe_load(f) or {}
    except FileNotFoundError:
        cfg = {}
    # Merge with defaults
    merged = DEFAULT_CONFIG.copy()
    merged.update(cfg)
    return merged

_config = load_config()

async def _post_alert(alert: Dict[str, Any]) -> bool:
    async with httpx.AsyncClient(timeout=_config["timeout_seconds"]) as client:
        try:
            response = await client.post(_config["endpoint"], json=alert)
            return response.status_code == 200
        except httpx.RequestError:
            return False

async def send_alert(alert: Dict[str, Any]) -> bool:
    """Send a single alert with exponential back‑off retry logic.
    Returns True on success, False after exhausting retries.
    """
    retries = 0
    while retries <= _config["max_retries"]:
        success = await _post_alert(alert)
        if success:
            return True
        wait = _config["backoff_factor"] * (2 ** retries)
        await asyncio.sleep(wait)
        retries += 1
    return False

# Helper to send a batch of alerts concurrently
async def dispatch_alerts(alerts: list[Dict[str, Any]]) -> list[bool]:
    tasks = [asyncio.create_task(send_alert(a)) for a in alerts]
    return await asyncio.gather(*tasks)

if __name__ == "__main__":
    # Simple demo
    sample_alert = {
        "type": "stage_density",
        "severity": "WARNING",
        "value": 0.92,
        "threshold": 0.85,
        "message": "Stage density exceeds threshold",
    }
    result = asyncio.run(send_alert(sample_alert))
    print("Alert sent" if result else "Failed to send alert")
