# constraint_engine.py
"""
Constraint Engine for Phase 2 – evaluates the live event state against configurable thresholds.
It reads thresholds from `constraints.yaml` and returns a list of alert dictionaries when
conditions are breached.
"""
import yaml
from typing import List, Dict, Any
from event_state import get_event_state

# Load thresholds (example structure)
# constraints.yaml:
# stage_density: 0.85
# entry_rate_per_min: 200
# food_density: 0.80

def load_constraints(path: str = "constraints.yaml") -> Dict[str, Any]:
    try:
        with open(path, "r") as f:
            return yaml.safe_load(f) or {}
    except FileNotFoundError:
        return {}

def evaluate_constraints(state: Dict[str, Any], constraints: Dict[str, Any]) -> List[Dict[str, Any]]:
    alerts = []
    
    # Check for immediate threats (highest priority)
    threat_detected = state.get("threat_detected", False)
    if threat_detected:
        detected_items = state.get("detected_items", [])
        items_str = ", ".join(detected_items) if detected_items else "Unknown Object"
        alerts.append({
            "type": "CRITICAL_THREAT",
            "severity": "CRITICAL",
            "value": 1.0,
            "threshold": 0.0,
            "message": f"RESTRICTED ITEMS DETECTED: {items_str}",
        })
        
    # Example checks
    stage_density = state.get("Cam_02_Stage")
    if stage_density is not None and stage_density > constraints.get("stage_density", 0.85):
        alerts.append({
            "type": "stage_density",
            "severity": "WARNING",
            "value": stage_density,
            "threshold": constraints.get("stage_density", 0.85),
            "message": "Stage density exceeds threshold",
        })
    entry_rate = state.get("rate_per_min")
    if entry_rate is not None and entry_rate > constraints.get("entry_rate_per_min", 200):
        alerts.append({
            "type": "entry_rate",
            "severity": "WARNING",
            "value": entry_rate,
            "threshold": constraints.get("entry_rate_per_min", 200),
            "message": "Entry rate per minute exceeds threshold",
        })
    food_density = state.get("Cam_03_Food")
    if food_density is not None and food_density > constraints.get("food_density", 0.80):
        alerts.append({
            "type": "food_density",
            "severity": "WARNING",
            "value": food_density,
            "threshold": constraints.get("food_density", 0.80),
            "message": "Food area density exceeds threshold",
        })
    return alerts

def run_evaluation():
    state_obj = get_event_state()
    current_state = state_obj.get_state()["current"]
    constraints = load_constraints()
    return evaluate_constraints(current_state, constraints)

if __name__ == "__main__":
    alerts = run_evaluation()
    for a in alerts:
        print(a)
