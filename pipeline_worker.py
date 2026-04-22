# pipeline_worker.py
"""
Background worker for Phase 2 – consumes telemetry payloads from the FastAPI queue,
updates the LangGraph event state, runs the constraint engine, and dispatches any
generated alerts via the webhook dispatcher.
"""
import asyncio
from typing import Dict, Any, List

# Import the shared queue from the FastAPI server
from server import telemetry_queue

# Import state management, constraint evaluation, and webhook dispatch
from event_state import get_event_state
from constraint_engine import load_constraints, evaluate_constraints
from webhook_dispatcher import dispatch_alerts

async def _process_payload(payload: Dict[str, Any]):
    """Process a single telemetry payload.
    1. Update the live event state.
    2. Evaluate constraints against the current state.
    3. If any alerts are generated, dispatch them.
    """
    # Update state
    state_obj = get_event_state()
    state_obj.update_state(payload)
    current_state = state_obj.get_state()["current"]

    # Load thresholds and evaluate
    constraints = load_constraints()
    alerts: List[Dict[str, Any]] = evaluate_constraints(current_state, constraints)

    if alerts:
        # Send alerts concurrently
        results = await dispatch_alerts(alerts)
        # Simple logging – in a real system you would use a proper logger
        for alert, ok in zip(alerts, results):
            print(f"Alert {alert['type']} dispatched: {'OK' if ok else 'FAIL'}")
    else:
        print("No alerts generated for this payload.")

async def worker_loop():
    """Continuously pull payloads from the queue and process them.
    The loop runs until the program is terminated.
    """
    while True:
        payload = await telemetry_queue.get()
        try:
            await _process_payload(payload)
        except Exception as e:
            # In production you would log the exception with traceback
            print(f"Error processing payload: {e}")
        finally:
            telemetry_queue.task_done()

def start_worker():
    """Entry point to launch the background worker.
    This can be called from the FastAPI startup event or run as a standalone script.
    """
    asyncio.run(worker_loop())

if __name__ == "__main__":
    # Simple demo: start the worker (will run indefinitely)
    print("Starting Phase 2 pipeline worker…")
    start_worker()
