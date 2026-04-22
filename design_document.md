# 📐 Project Sentinel — Design Document

> **Version**: 1.0  
> **Date**: 2026-03-02  
> **Status**: Draft  

---

## 1. Executive Summary

Project Sentinel is a **3-tier autonomous crowd and security management system** designed for live event environments. It uses computer vision to monitor crowd dynamics, an agentic AI brain to evaluate safety constraints in real-time, and an interactive web dashboard to visualise the venue and autonomously dispatch volunteers to incident zones.

The system is architected for **demo-day deployment** using a local network (bypassing cloud/hardware limitations) with 1 live webcam and 2 simulated feeds.

---

## 2. System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    PROJECT SENTINEL                          │
├──────────────┬──────────────────┬───────────────────────────┤
│   LAYER 1    │     LAYER 2      │         LAYER 3           │
│  Perception  │  Orchestration   │      Action & Web         │
│  (Vision AI) │  (Agentic AI)    │   (Command Center)        │
├──────────────┼──────────────────┼───────────────────────────┤
│              │                  │                           │
│  Cam_01_Entry│   FastAPI Server │   Express.js API          │
│  (YOLOv10)   │        ↓         │        ↓                  │
│       ↓      │   LangGraph      │   React Dashboard         │
│  Cam_02_Stage│   State Engine   │   - SVG Venue Map         │
│  (CSRNet)    │        ↓         │   - Alert Panel           │
│       ↓      │   Constraint     │   - Volunteer Tracker     │
│  Cam_03_Food │   Evaluator      │   - Task Board            │
│  (CSRNet)    │        ↓         │        ↓                  │
│       ↓      │   Webhook        │   Auto Task Assignment    │
│  JSON Output │   Dispatcher     │   (Nearest Volunteer)     │
│              │                  │                           │
└──────┬───────┴────────┬─────────┴───────────┬───────────────┘
       │  REST/WS (3s)  │   Webhook (POST)    │
       └────────────────┘                     │
                                              ↓
                                    Volunteer Devices (Simulated)
```

### 2.1 Layer Responsibilities

| Layer | Role | Technology | Communication |
|-------|------|-----------|---------------|
| **Layer 1 — Perception** | Capture video, detect persons, estimate density, emit telemetry | Python, OpenCV, YOLOv10, CSRNet | REST POST every 3s → Layer 2 |
| **Layer 2 — Orchestration** | Ingest telemetry, maintain event state, evaluate constraints, dispatch alerts | Python, FastAPI, LangGraph | Webhook POST → Layer 3 |
| **Layer 3 — Action** | Display dashboard, manage volunteers, assign tasks automatically | Node.js, React, Express, Prisma | WebSocket → Browser |

---

## 3. Data Flow Design

### 3.1 Telemetry Flow (Layer 1 → Layer 2)

```
Camera Frames  →  Detection Engine  →  Telemetry Builder  →  HTTP POST
                                                                  ↓
                                                          Layer 2 /api/ingest
```

**Payload Schemas:**

```json
// Entry Camera
{
  "camera_id": "Cam_01_Entry",
  "timestamp": "2026-03-02T15:30:00Z",
  "total_entered": 342,
  "rate_per_min": 12
}

// Zone Camera
{
  "camera_id": "Cam_02_Stage",
  "timestamp": "2026-03-02T15:30:00Z",
  "density_score": 0.73
}
```

### 3.2 Alert Flow (Layer 2 → Layer 3)

```
Event State  →  Constraint Engine  →  Alert Generated  →  Webhook POST
                                                              ↓
                                                    Layer 3 /api/webhooks/alerts
```

**Alert Schema:**

```json
{
  "alert_id": "ALT-20260302-001",
  "severity": "CRITICAL",
  "zone": "Cam_02_Stage",
  "metric": "density_score",
  "value": 0.91,
  "threshold": 0.85,
  "recommended_action": "Deploy crowd control to Stage area",
  "timestamp": "2026-03-02T15:31:00Z"
}
```

### 3.3 Task Assignment Flow (Layer 3 Internal)

```
Alert Received  →  Task Engine  →  Find Nearest Volunteer  →  Assign Task
                                          ↓
                                   Update Dashboard (WebSocket)
```

---

## 4. Component Design

### 4.1 Layer 1 — Perception Components

| Component | File | Responsibility |
|-----------|------|---------------|
| **CaptureManager** | `capture_manager.py` | Multi-threaded camera capture with frame queues |
| **EntryDetector** | `entry_detector.py` | YOLOv10 inference + line-crossing counter |
| **ZoneDensity** | `zone_density.py` | CSRNet density estimation (mock/real) |
| **TelemetryBuilder** | `telemetry_builder.py` | JSON payload construction and validation |
| **DataTransmitter** | `data_transmitter.py` | Async HTTP push with retry logic |

### 4.2 Layer 2 — Orchestration Components

| Component | File | Responsibility |
|-----------|------|---------------|
| **IngestionServer** | `server.py` | FastAPI app receiving telemetry |
| **EventState** | `event_state.py` | LangGraph state graph definition |
| **StateNodes** | `state_nodes.py` | Individual state transition logic |
| **ConstraintEngine** | `constraint_engine.py` | Threshold evaluation and alert generation |
| **WebhookDispatcher** | `webhook_dispatcher.py` | Async webhook delivery to Layer 3 |

### 4.3 Layer 3 — Web Components

| Component | File | Responsibility |
|-----------|------|---------------|
| **API Server** | `server/index.js` | Express.js HTTP + WebSocket server |
| **WebhookController** | `server/webhookController.js` | Receive and store alerts |
| **TaskEngine** | `server/taskEngine.js` | Generate tasks and assign volunteers |
| **VenueMap** | `client/VenueMap.jsx` | SVG map with zone overlays |
| **VolunteerDots** | `client/VolunteerDots.jsx` | Animated volunteer markers |
| **AlertPanel** | `client/AlertPanel.jsx` | Real-time alert feed |
| **TaskBoard** | `client/TaskBoard.jsx` | Task list with assignments |

---

## 5. Database Design (Layer 3)

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│    Alert      │    │    Task       │    │  Volunteer   │
├──────────────┤    ├──────────────┤    ├──────────────┤
│ id           │    │ id           │    │ id           │
│ alert_id     │◄──┐│ alert_id (FK)│    │ name         │
│ severity     │   ││ title        │    │ status       │
│ zone         │   ││ description  │    │ current_x    │
│ metric       │   └│ volunteer_id │───►│ current_y    │
│ value        │    │ status       │    │ assigned_task│
│ threshold    │    │ created_at   │    │ last_updated │
│ action       │    │ completed_at │    └──────────────┘
│ acknowledged │    └──────────────┘
│ timestamp    │
└──────────────┘
```

---

## 6. State Machine Design (Layer 2 — LangGraph)

```
         ┌─────────────┐
         │   INGEST     │  ← Receives telemetry
         └──────┬───────┘
                │
                ▼
         ┌─────────────┐
         │   UPDATE     │  ← Updates Event State
         │   STATE      │
         └──────┬───────┘
                │
                ▼
         ┌─────────────┐
         │  EVALUATE    │  ← Checks constraints
         └──────┬───────┘
                │
           ┌────┴────┐
           │         │
      Normal     Breached
           │         │
           ▼         ▼
      ┌────────┐ ┌──────────┐
      │  LOG   │ │  ALERT   │ → Webhook POST
      └────────┘ └──────────┘
```

---

## 7. Security Considerations

| Concern | Mitigation |
|---------|-----------|
| Unauthorized webhook access | Shared secret in webhook headers (`X-Sentinel-Secret`) |
| Data tampering | Payload HMAC signatures for inter-layer messages |
| Dashboard access | Basic auth for demo; JWT for production |
| Camera feed exposure | Feeds processed locally, never transmitted over network |

---

## 8. Performance Targets

| Metric | Target |
|--------|--------|
| Layer 1 detection latency | < 1 second per frame |
| Telemetry push interval | 3 seconds ± 200ms |
| Layer 2 state update | < 100ms |
| Alert-to-dashboard latency | < 2 seconds end-to-end |
| Volunteer position update | Every 2 seconds |
| Task assignment time | < 2 seconds from alert |
| Dashboard FPS (SVG rendering) | ≥ 30 FPS |
| CPU usage (Layer 1) | ≤ 60% on host |

---

## 9. Demo Day Configuration

- **Hardware**: 1 laptop running all 3 layers + 1 USB webcam
- **Dummy Feeds**: 2 pre-recorded crowd video files looped
- **Network**: Localhost (`127.0.0.1`) for all inter-layer communication
- **Ports**: Layer 1 (n/a, client-only), Layer 2 (`:8000`), Layer 3 API (`:3001`), Layer 3 UI (`:5173`)
- **Duration**: 5-minute live demo showcasing full pipeline

---

## 10. Future Extensions (Post-Demo)

| Feature | Description |
|---------|-------------|
| Cloud deployment | Migrate Layer 2 to AWS EC2, Layer 3 to Vercel/AWS |
| Real CSRNet inference | Deploy CSRNet on GPU for actual density estimation |
| Multi-event support | Tenant isolation for concurrent events |
| Mobile volunteer app | React Native app replacing GPS simulation |
| Historical analytics | Time-series dashboards with Grafana |
| Anomaly detection | ML-based anomaly detection on crowd patterns |
