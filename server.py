# server.py
"""
FastAPI ingestion server for Phase 2 – receives telemetry JSON from Phase 1.
It validates the payload against the schema defined in the implementation plan and puts
the validated data onto an in‑memory async queue for the LangGraph worker.
"""
import asyncio
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ValidationError, validator

from typing import List, Dict, Any
import time
import os
import cv2
import volunteer_db

# Global configuration for thresholds
THRESHOLDS = {
    "warning": 5,
    "critical": 15
}

# To avoid circular imports, we'll keep these as None and set them from run_pipeline.py
webcam_handler = None
stage_handler = None
food_handler = None 
zone_estimator = None 
detectors = {} # Map of cam_id -> EntryDetector instance

app = FastAPI(title="Project Sentinel – Ingestion Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3001",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3001",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/resolve/{cam_id}")
async def resolve_zone_endpoint(cam_id: str):
    """Mark a zone as resolved: reset counts and clear alert cooldown."""
    if cam_id in detectors:
        detectors[cam_id].reset_counts()
        from sentinel_alerts import resolve_zone
        resolve_zone(cam_id)
        return {"ok": True, "message": f"Zone {cam_id} resolved and counts reset."}
    raise HTTPException(status_code=404, detail="Detector not found")



# Global async queue shared with the pipeline worker

telemetry_queue: asyncio.Queue[Dict[str, Any]] = asyncio.Queue()
received_payloads: List[Dict[str, Any]] = []  # Store received payloads for test debugging

class EntryTelemetry(BaseModel):
    camera_id: str
    total_entered: int
    rate_per_min: int
    threat_detected: bool = False
    detected_items: List[str] = []

    @validator("total_entered", "rate_per_min")
    def non_negative(cls, v):
        if v < 0:
            raise ValueError("must be non‑negative")
        return v

class ZoneTelemetryItem(BaseModel):
    camera_id: str
    density_score: float

    @validator("density_score")
    def within_range(cls, v):
        if not (0.0 <= v <= 1.0):
            raise ValueError("density_score must be between 0.0 and 1.0")
        return v

class TelemetryPayload(BaseModel):
    timestamp: str  # ISO‑8601 UTC timestamp
    entry_telemetry: EntryTelemetry
    zone_telemetry: List[ZoneTelemetryItem]

@app.post("/api/ingest", status_code=200)
async def ingest(payload: Dict[str, Any]):
    """Validate incoming JSON and enqueue it for processing.
    FastAPI will automatically parse the request body as JSON.
    """
    try:
        validated = TelemetryPayload(**payload)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.errors())
    received_payloads.append(validated.dict())
    await telemetry_queue.put(validated.dict())
    return {"detail": "payload accepted"}

@app.get("/debug/payloads", response_model=List[Dict[str, Any]])
async def debug_payloads():
    """Return all received telemetry payloads for testing purposes."""
    return received_payloads

@app.get("/api/volunteers")
async def get_volunteers():
    """List all registered volunteers and their status."""
    return volunteer_db.list_volunteers()

@app.post("/api/thresholds")
async def update_thresholds(data: Dict[str, int]):
    """Update the alert thresholds."""
    global THRESHOLDS
    if "warning" in data and "critical" in data:
        THRESHOLDS["warning"] = data["warning"]
        THRESHOLDS["critical"] = data["critical"]
        return {"ok": True, "thresholds": THRESHOLDS}
    raise HTTPException(status_code=400, detail="Invalid threshold data")

@app.post("/api/assign")
async def assign_volunteer_endpoint(data: Dict[str, Any]):
    """Manually assign a volunteer to a zone."""
    zone_name = data.get('zone_name', 'Unknown Zone')
    task = data.get('task', 'Manage crowd')
    
    result = volunteer_db.assign_volunteer(
        data.get('zone_id'), 
        zone_name, 
        task,
        volunteer_id=data.get('volunteer_id')
    )
    if result:
        vol_id, vol_name = result
        # Notify the volunteer via AWS SNS/SES
        try:
            from sentinel_alerts import send_dispatch_order
            send_dispatch_order(vol_name, zone_name, task)
        except Exception as e:
            print(f"[Server] Notification error: {e}")
            
        return {"ok": True, "volunteer_name": vol_name, "volunteer_id": vol_id}
    raise HTTPException(status_code=409, detail="No volunteers available")

@app.post("/api/ack/{assignment_id}")
async def ack_assignment(assignment_id: int):
    """Acknowledge a task by assignment ID."""
    success = volunteer_db.acknowledge_task(assignment_id)
    if success:
        return {"ok": True}
    raise HTTPException(status_code=404, detail="Assignment not found")

async def mjpeg_generator(get_latest_callable):
    """Generator for MJPEG streaming."""
    while True:
        latest = await asyncio.get_event_loop().run_in_executor(None, get_latest_callable)
        if latest is None:
            await asyncio.sleep(0.1)
            continue
        
        if isinstance(latest, tuple):
            frame_bytes, _ = latest
        else:
            _, jpeg = cv2.imencode('.jpg', latest)
            frame_bytes = jpeg.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        await asyncio.sleep(0.05) 

@app.get("/dashboard")
async def get_dashboard():
    """Serve the Command Center dashboard."""
    return FileResponse("dashboard.html")

@app.get("/heatmap.png")
async def get_heatmap_image():
    """Serve the latest 3D heatmap surface plot."""
    try:
        from heatmap_tracker import heatmap_lock
        if os.path.exists("heatmap_3d.png"):
            with heatmap_lock:
                with open("heatmap_3d.png", "rb") as f:
                    content = f.read()
            from fastapi import Response
            return Response(content=content, media_type="image/png")
    except Exception:
        pass
    raise HTTPException(status_code=404, detail="Heatmap not yet generated")

@app.get("/video/webcam")
async def video_webcam():
    """Stream for the webcam feed."""
    if webcam_handler is None:
        raise HTTPException(status_code=503, detail="Webcam handler not initialized")
    return StreamingResponse(mjpeg_generator(webcam_handler.get_latest_frame),
                             media_type="multipart/x-mixed-replace; boundary=frame")

@app.get("/video/stage")
async def video_stage():
    """Stream for the stage video feed with heatmap overlay."""
    if stage_handler is None:
        raise HTTPException(status_code=503, detail="Stage handler not initialized")
    
    def get_stage_with_overlay():
        frame = stage_handler.get_latest_raw()
        if frame is None: return None
        
        if zone_estimator:
            overlay_data = zone_estimator.get_overlay("Cam_02_Stage")
            if overlay_data:
                overlay, alpha = overlay_data
                if overlay.shape[:2] == frame.shape[:2]:
                    frame = cv2.addWeighted(frame, 1-alpha, overlay, alpha, 0)
        return frame

    return StreamingResponse(mjpeg_generator(get_stage_with_overlay),
                             media_type="multipart/x-mixed-replace; boundary=frame")

@app.get("/video/food")
async def video_food():
    """Stream for the food area video feed with heatmap overlay."""
    if food_handler is None:
        raise HTTPException(status_code=503, detail="Food handler not initialized")
    
    def get_food_with_overlay():
        frames = food_handler.get_latest_frames()
        if frames is None or frames[1] is None: return None
        frame = frames[1].copy() # Use copy to avoid modifying the original if shared
        
        if zone_estimator:
            overlay_data = zone_estimator.get_overlay("Cam_03_Food")
            if overlay_data:
                overlay, alpha = overlay_data
                if overlay.shape[:2] == frame.shape[:2]:
                    frame = cv2.addWeighted(frame, 1-alpha, overlay, alpha, 0)
        return frame

    return StreamingResponse(mjpeg_generator(get_food_with_overlay),
                             media_type="multipart/x-mixed-replace; boundary=frame")

@app.get("/counts")
async def current_counts():
    """Return latest person counts."""
    # Safety checks to avoid 500 errors if data isn't ready
    webcam_val = webcam_handler.get_total_entered() if webcam_handler else 0
    rate_val = webcam_handler.get_rate() if (webcam_handler and hasattr(webcam_handler, 'get_rate')) else 0
    
    stage_val = stage_handler.get_count() if (stage_handler and hasattr(stage_handler, 'get_count')) else 0
    food_val = food_handler.get_count() if (food_handler and hasattr(food_handler, 'get_count')) else 0

    return {
        "webcam": webcam_val,
        "rate": rate_val,
        "stage": stage_val,
        "food": food_val
    }


@app.on_event("startup")
async def startup_event():
    """Start the background pipeline worker on FastAPI startup."""
    print("[Server] Initializing database...")
    volunteer_db.init_db()
    from pipeline_worker import worker_loop
    asyncio.create_task(worker_loop())

# The server can be started with: `uvicorn server:app --reload --port 8000`
