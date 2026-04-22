# server.py
"""
FastAPI ingestion server for Phase 2 – receives telemetry JSON from Phase 1.
It validates the payload against the schema defined in the implementation plan and puts
the validated data onto an in‑memory async queue for the LangGraph worker.
"""
import asyncio
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ValidationError, validator

from typing import List, Dict, Any
import time

# To avoid circular imports, we'll keep these as None and set them from run_pipeline.py
webcam_handler = None
stage_handler = None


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

def mjpeg_generator(get_latest_callable):
    """Generator for MJPEG streaming."""
    while True:
        latest = get_latest_callable()
        if latest is None:
            time.sleep(0.1)
            continue
        
        # If it's the webcam, it might be a raw frame or (bytes, count)
        # Our VideoFeedHandler returns (bytes, count)
        # Our WebcamFeedHandler returns raw frame (for now, let's normalize)
        if isinstance(latest, tuple):
            frame_bytes, _ = latest
        else:
            # Assume it's a raw opencv frame from WebcamFeedHandler
            import cv2
            _, jpeg = cv2.imencode('.jpg', latest)
            frame_bytes = jpeg.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        time.sleep(0.05) # Cap at ~20 FPS for streaming

@app.get("/video/webcam")
async def video_webcam():
    """Stream for the webcam feed."""
    if webcam_handler is None:
        raise HTTPException(status_code=503, detail="Webcam handler not initialized")
    return StreamingResponse(mjpeg_generator(webcam_handler.get_latest_frame),
                             media_type="multipart/x-mixed-replace; boundary=frame")

@app.get("/video/stage")
async def video_stage():
    """Stream for the stage video feed."""
    if stage_handler is None:
        raise HTTPException(status_code=503, detail="Stage handler not initialized")
    return StreamingResponse(mjpeg_generator(stage_handler.get_latest),
                             media_type="multipart/x-mixed-replace; boundary=frame")

@app.get("/counts")
async def current_counts():
    """Return latest person counts."""
    return {
        "webcam": webcam_handler.get_total_entered() if webcam_handler else 0,
        "stage": stage_handler.get_latest()[1] if (stage_handler and stage_handler.get_latest()) else 0
    }


@app.on_event("startup")
async def startup_event():
    """Start the background pipeline worker on FastAPI startup."""
    from pipeline_worker import worker_loop
    asyncio.create_task(worker_loop())

# The server can be started with: `uvicorn server:app --reload --port 8000`
