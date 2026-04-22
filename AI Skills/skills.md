# 🧠 Project Sentinel — AI & Technical Skills Reference

> A comprehensive breakdown of every skill, algorithm, and technology required to build the 3-tier autonomous crowd and security management system.

---

## 1. Computer Vision (CV) Skills

### 1.1 Multi-Threaded Video Capture
- **What**: Concurrent frame capture from multiple cameras without I/O blocking
- **Libraries**: OpenCV (`cv2.VideoCapture`), Python `threading` / `concurrent.futures`
- **Why**: Ensures each camera feed runs independently; prevents one slow feed from stalling others

### 1.2 Object Detection — YOLOv10
- **What**: Real-time person detection on the entry camera feed
- **Model**: YOLOv10-nano (`yolov10n.pt`) via Ultralytics
- **Why**: State-of-the-art speed/accuracy trade-off; NMS-free architecture reduces post-processing latency
- **Key Concepts**: Bounding-box regression, confidence thresholds, class filtering (person class only)

### 1.3 Line-Crossing / Counting Algorithm
- **What**: Detect when a detected person crosses a virtual line to increment the entry counter
- **Technique**: Centroid tracking + directional line-intersection test
- **Libraries**: OpenCV, NumPy
- **Why**: Converts raw detections into actionable entry/exit counts

### 1.4 Crowd Density Estimation — CSRNet (Simulated)
- **What**: Estimate crowd density as a normalised score (0.0–1.0) per zone
- **Model**: CSRNet (Congested Scene Recognition Network) — simulated for demo
- **Architecture**: VGG-16 front-end + dilated convolutional back-end for density map generation
- **Why**: Provides spatial density understanding beyond simple head counts
- **Demo Approach**: Mock density values following realistic curves; switchable to real inference with GPU

### 1.5 Frame Rate Optimisation
- **What**: Processing only 1 frame per second instead of full 30 FPS
- **Technique**: Frame skipping with timestamp-based sampling
- **Why**: Reduces CPU overhead by ~97% while maintaining sufficient detection accuracy for crowd analytics

---

## 2. Artificial Intelligence & Agentic AI Skills

### 2.1 LangGraph — Stateful Agent Orchestration
- **What**: Build a stateful, graph-based agent that evaluates incoming sensor data and makes decisions
- **Library**: LangGraph (by LangChain)
- **Key Concepts**: State graphs, nodes, conditional edges, state persistence
- **Why**: Enables reactive decision-making — the system autonomously decides when to trigger alerts

### 2.2 LangChain Integration
- **What**: Foundation framework for building LLM-powered applications
- **Usage**: Tool integration, prompt management, chain composition
- **Why**: Provides the building blocks for the agentic orchestration layer

### 2.3 Constraint-Based Reasoning
- **What**: Rule engine that evaluates real-time metrics against configurable thresholds
- **Technique**: Conditional evaluation with severity classification (WARNING / CRITICAL / EMERGENCY)
- **Why**: Core decision logic — determines WHEN the system should act

### 2.4 Alert Debouncing & Deduplication
- **What**: Prevent alert flooding by enforcing minimum intervals between same-type alerts
- **Technique**: Time-windowed deduplication with configurable cooldown periods
- **Why**: Ensures operators receive actionable alerts, not noise

---

## 3. Backend Engineering Skills

### 3.1 FastAPI — Python Async Web Server
- **What**: High-performance async Python web framework for Layer 2
- **Libraries**: FastAPI, Uvicorn, Pydantic
- **Why**: Native async support, automatic API docs, Pydantic validation

### 3.2 Express.js — Node.js Web Server
- **What**: Web server framework for Layer 3 backend
- **Libraries**: Express.js, Node.js
- **Why**: Mature ecosystem, middleware support, easy WebSocket integration

### 3.3 REST API Design
- **What**: Design and implement RESTful endpoints for inter-layer communication
- **Key Concepts**: HTTP methods, status codes, JSON payloads, error handling
- **Endpoints**: `/api/ingest` (Layer 2), `/api/webhooks/alerts` (Layer 3)

### 3.4 WebSocket Communication
- **What**: Bi-directional real-time data streaming
- **Libraries**: `websockets` (Python), `socket.io` (Node.js)
- **Why**: Pushes live updates to the dashboard without polling

### 3.5 Webhook Architecture
- **What**: Event-driven HTTP POST notifications between services
- **Pattern**: Publisher (Layer 2) → Subscriber (Layer 3)
- **Features**: Retry with exponential backoff, delivery confirmation, payload signing

### 3.6 Database Management
- **What**: Persist alerts, tasks, volunteer data, and event history
- **Technology**: SQLite (demo) / PostgreSQL (production)
- **ORM**: Prisma
- **Why**: Structured storage for audit trails, task tracking, and historical analysis

---

## 4. Frontend & Visualisation Skills

### 4.1 React 18+ — Component Architecture
- **What**: Build the interactive command center dashboard
- **Key Concepts**: Functional components, hooks, state management, real-time data binding
- **Why**: Component-based architecture enables modular, maintainable UI

### 4.2 SVG Map Rendering
- **What**: Render an interactive 2D venue map using inline SVG
- **Libraries**: React SVG, D3.js (optional)
- **Features**: Zone highlighting, density overlays, click interactions

### 4.3 Real-Time Data Visualisation
- **What**: Display live metrics, charts, and status indicators
- **Libraries**: Chart.js / Recharts, React state + WebSocket
- **Visualisations**: Entry rate graph, density gauges, alert timeline

### 4.4 GPS Simulation & Dot Plotting
- **What**: Simulate volunteer GPS coordinates and render as animated dots on the SVG map
- **Technique**: Random walk within venue bounds, smooth CSS/SVG transitions
- **Why**: Demonstrates the dispatch system without requiring real GPS hardware

### 4.5 CSS Animations & Micro-Interactions
- **What**: Alert pulse effects, volunteer movement transitions, zone colour fades
- **Why**: Makes the dashboard feel alive and professional for demo day

---

## 5. Algorithm & Data Structure Skills

### 5.1 Nearest-Neighbour (Proximity) Algorithm
- **What**: Find the closest available volunteer to an alert zone
- **Formula**: Euclidean distance — `√((x₂-x₁)² + (y₂-y₁)²)`
- **Complexity**: O(n) per query where n = number of volunteers
- **Why**: Core logic for autonomous task assignment

### 5.2 Centroid Tracking
- **What**: Track detected persons across frames using bounding-box centroids
- **Technique**: Frame-to-frame centroid matching with distance threshold
- **Why**: Required for accurate line-crossing detection

### 5.3 Exponential Backoff
- **What**: Retry failed network requests with increasing delays
- **Formula**: `delay = base × 2^attempt + random_jitter`
- **Why**: Prevents thundering-herd problems on network failures

### 5.4 Rolling Window Statistics
- **What**: Maintain rolling 5-minute metric history for trend analysis
- **Structure**: Circular buffer / deque with timestamp-based eviction
- **Why**: Enables rate calculations and trend detection

---

## 6. DevOps & Infrastructure Skills

### 6.1 Local Network Architecture
- **What**: Run all 3 layers on a local network (or single machine using localhost)
- **Why**: Bypasses cloud/hardware limitations for demo day

### 6.2 Configuration Management
- **What**: Externalise all thresholds, endpoints, and parameters into YAML/JSON configs
- **Files**: `camera_config.yaml`, `thresholds.yaml`, `webhook_config.yaml`
- **Why**: Enables rapid tuning during demo without code changes

### 6.3 Logging & Monitoring
- **What**: Structured logging across all 3 layers
- **Libraries**: Python `logging`, Node.js `winston` / `pino`
- **Why**: Essential for debugging in a multi-service architecture

### 6.4 Process Management
- **What**: Coordinate startup/shutdown of all 3 layers
- **Tools**: Shell scripts, `concurrently` (npm), Docker Compose (optional)
- **Why**: Ensures clean demo startup

---

## Tech Stack Summary

| Layer | Language | Key Frameworks / Libraries | AI / CV |
|-------|----------|---------------------------|---------|
| **Layer 1 — Perception** | Python 3.10+ | OpenCV 4.x, Ultralytics, NumPy, PyTorch | YOLOv10, CSRNet (mock), Line-Crossing |
| **Layer 2 — Orchestration** | Python 3.10+ | FastAPI, LangGraph, LangChain, Pydantic | Agentic AI, Constraint Reasoning |
| **Layer 3 — Web** | JavaScript/TypeScript | React 18, Vite, Express.js, Prisma, Socket.IO | Nearest-Neighbour Assignment |
| **Data** | — | SQLite / PostgreSQL, JSON, YAML | — |
| **Infra** | — | Localhost networking, Docker (optional) | — |

---

## AI Algorithms & CV Applications Summary

| Algorithm / Model | Type | Layer | Purpose |
|---|---|---|---|
| **YOLOv10** | Object Detection (CNN) | Layer 1 | Detect persons at entry gate |
| **Line-Crossing** | Geometric Algorithm | Layer 1 | Count directional entries |
| **CSRNet** | Density Estimation (CNN) | Layer 1 | Estimate crowd density per zone |
| **Centroid Tracking** | Tracking Algorithm | Layer 1 | Track persons across frames |
| **LangGraph Agent** | Stateful Agentic AI | Layer 2 | Evaluate state and trigger decisions |
| **Constraint Engine** | Rule-Based AI | Layer 2 | Threshold evaluation and alerting |
| **Nearest-Neighbour** | Proximity Algorithm | Layer 3 | Assign closest volunteer to alert |
| **Exponential Backoff** | Retry Algorithm | All | Resilient inter-service communication |
