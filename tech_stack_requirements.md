# 🛠️ Project Sentinel — Tech Stack Requirements Document

> **Version**: 1.0  
> **Date**: 2026-03-02  

---

## 1. Overview

This document specifies every technology, library, framework, and tool required to build and deploy Project Sentinel across all 3 layers. Each entry includes the version, purpose, and installation command.

---

## 2. Layer 1 — Perception (Vision AI)

### 2.1 Runtime & Language

| Technology | Version | Purpose |
|-----------|---------|---------|
| **Python** | 3.10+ | Core language for vision pipeline |
| **pip** | Latest | Package manager |
| **venv** | Built-in | Virtual environment isolation |

### 2.2 Computer Vision

| Library | Version | Purpose | Install |
|---------|---------|---------|---------|
| **OpenCV** (`opencv-python`) | 4.8+ | Video capture, frame processing, drawing | `pip install opencv-python` |
| **Ultralytics** | 8.1+ | YOLOv10 model loading and inference | `pip install ultralytics` |
| **PyTorch** | 2.1+ | Deep learning backend for YOLO & CSRNet | `pip install torch torchvision` |
| **NumPy** | 1.24+ | Array operations, mathematical computations | `pip install numpy` |

### 2.3 Networking & Data

| Library | Version | Purpose | Install |
|---------|---------|---------|---------|
| **requests** | 2.31+ | HTTP POST to Layer 2 (sync) | `pip install requests` |
| **httpx** | 0.25+ | Async HTTP client (alternative) | `pip install httpx` |
| **websockets** | 12.0+ | WebSocket client (optional) | `pip install websockets` |
| **PyYAML** | 6.0+ | Configuration file parsing | `pip install pyyaml` |

### 2.4 AI Models

| Model | Variant | Size | Source |
|-------|---------|------|--------|
| **YOLOv10** | yolov10n (nano) | ~6 MB | Ultralytics Hub / GitHub |
| **CSRNet** | VGG-16 backbone | ~50 MB | Mock for demo; real weights from PyTorch Hub |

### 2.5 Layer 1 — `requirements.txt`

```
opencv-python>=4.8.0
ultralytics>=8.1.0
torch>=2.1.0
torchvision>=0.16.0
numpy>=1.24.0
requests>=2.31.0
httpx>=0.25.0
websockets>=12.0
pyyaml>=6.0
```

---

## 3. Layer 2 — Orchestration (Agentic AI)

### 3.1 Runtime & Language

| Technology | Version | Purpose |
|-----------|---------|---------|
| **Python** | 3.10+ | Core language for orchestration server |

### 3.2 Web Framework

| Library | Version | Purpose | Install |
|---------|---------|---------|---------|
| **FastAPI** | 0.104+ | Async web framework for REST API | `pip install fastapi` |
| **Uvicorn** | 0.24+ | ASGI server to run FastAPI | `pip install uvicorn[standard]` |
| **Pydantic** | 2.5+ | Data validation and serialization | `pip install pydantic` |

### 3.3 AI & Agentic Framework

| Library | Version | Purpose | Install |
|---------|---------|---------|---------|
| **LangGraph** | 0.0.40+ | Stateful agent graph orchestration | `pip install langgraph` |
| **LangChain** | 0.1+ | Foundation LLM framework | `pip install langchain` |
| **LangChain-Core** | 0.1+ | Core abstractions | `pip install langchain-core` |

### 3.4 Networking

| Library | Version | Purpose | Install |
|---------|---------|---------|---------|
| **httpx** | 0.25+ | Async HTTP client for webhook dispatch | `pip install httpx` |
| **aiohttp** | 3.9+ | Alternative async HTTP library | `pip install aiohttp` |

### 3.5 Layer 2 — `requirements.txt`

```
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
pydantic>=2.5.0
langgraph>=0.0.40
langchain>=0.1.0
langchain-core>=0.1.0
httpx>=0.25.0
aiohttp>=3.9.0
pyyaml>=6.0
```

---

## 4. Layer 3 — Action & Web (Command Center)

### 4.1 Runtime & Language

| Technology | Version | Purpose |
|-----------|---------|---------|
| **Node.js** | 20 LTS+ | JavaScript runtime for backend |
| **npm** | 10+ | Package manager |

### 4.2 Backend

| Package | Version | Purpose | Install |
|---------|---------|---------|---------|
| **Express.js** | 4.18+ | HTTP server framework | `npm install express` |
| **Socket.IO** | 4.7+ | Real-time WebSocket communication | `npm install socket.io` |
| **Prisma** | 5.7+ | Database ORM | `npm install prisma @prisma/client` |
| **cors** | 2.8+ | Cross-origin resource sharing | `npm install cors` |
| **dotenv** | 16+ | Environment variable management | `npm install dotenv` |
| **winston** | 3.11+ | Structured logging | `npm install winston` |
| **express-rate-limit** | 7+ | API rate limiting | `npm install express-rate-limit` |

### 4.3 Frontend

| Package | Version | Purpose | Install |
|---------|---------|---------|---------|
| **React** | 18.2+ | UI component library | `npm install react react-dom` |
| **Vite** | 5.0+ | Build tool and dev server | `npm create vite@latest` |
| **React Router** | 6.20+ | Client-side routing | `npm install react-router-dom` |
| **Socket.IO Client** | 4.7+ | WebSocket client | `npm install socket.io-client` |
| **Recharts** | 2.10+ | Data visualisation / charts | `npm install recharts` |
| **D3.js** | 7.8+ | SVG map manipulation (optional) | `npm install d3` |
| **Axios** | 1.6+ | HTTP client for API calls | `npm install axios` |
| **Lucide React** | 0.294+ | Icon library | `npm install lucide-react` |

### 4.4 Database

| Technology | Version | Purpose |
|-----------|---------|---------|
| **SQLite** | 3.40+ | Embedded database (demo) |
| **PostgreSQL** | 15+ | Production database (optional) |

### 4.5 Layer 3 — `package.json` Dependencies

```json
{
  "dependencies": {
    "express": "^4.18.0",
    "socket.io": "^4.7.0",
    "@prisma/client": "^5.7.0",
    "cors": "^2.8.0",
    "dotenv": "^16.0.0",
    "winston": "^3.11.0",
    "express-rate-limit": "^7.0.0"
  },
  "devDependencies": {
    "prisma": "^5.7.0",
    "nodemon": "^3.0.0"
  }
}
```

```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "socket.io-client": "^4.7.0",
    "recharts": "^2.10.0",
    "axios": "^1.6.0",
    "lucide-react": "^0.294.0",
    "d3": "^7.8.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.2.0",
    "vite": "^5.0.0"
  }
}
```

---

## 5. Development Tools

| Tool | Version | Purpose |
|------|---------|---------|
| **Git** | 2.40+ | Version control |
| **VS Code** | Latest | IDE |
| **Postman** / **Thunder Client** | Latest | API testing |
| **Docker** | 24+ | Containerisation (optional) |
| **Docker Compose** | 2.20+ | Multi-container orchestration (optional) |

---

## 6. Hardware Requirements (Demo Day)

| Component | Minimum Spec |
|-----------|-------------|
| **CPU** | Intel i5 / AMD Ryzen 5 (8th gen+) or Apple M1 |
| **RAM** | 16 GB |
| **Storage** | 10 GB free (models + dependencies) |
| **GPU** | Not required (CPU inference with YOLOv10-nano) |
| **Webcam** | 1× USB webcam (720p minimum) |
| **Network** | Localhost (no external network required) |
| **OS** | Windows 10/11, macOS 12+, or Ubuntu 20.04+ |

---

## 7. Environment Setup Summary

### Step 1 — Clone & Setup Layer 1

```bash
cd layer1-perception
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Step 2 — Clone & Setup Layer 2

```bash
cd layer2-orchestration
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8000
```

### Step 3 — Clone & Setup Layer 3

```bash
# Backend
cd layer3-web/server
npm install
npx prisma generate
npx prisma db push
node index.js

# Frontend
cd layer3-web/client
npm install
npm run dev
```

---

## 8. Port Allocation

| Service | Port | Protocol |
|---------|------|----------|
| Layer 2 — FastAPI | `8000` | HTTP + WebSocket |
| Layer 3 — Express API | `3001` | HTTP + WebSocket |
| Layer 3 — React Dev Server | `5173` | HTTP |
| SQLite DB | N/A | File-based |
| PostgreSQL (if used) | `5432` | TCP |

---

## 9. Version Compatibility Matrix

| Component | Minimum Python | Minimum Node.js | Notes |
|-----------|---------------|-----------------|-------|
| OpenCV | 3.8 | — | 3.10+ recommended |
| Ultralytics (YOLO) | 3.8 | — | 3.10+ recommended |
| FastAPI | 3.8 | — | 3.10+ for modern typing |
| LangGraph | 3.9 | — | 3.10+ recommended |
| Express.js | — | 18+ | 20 LTS recommended |
| React 18 | — | 16+ | 20 LTS recommended |
| Prisma | — | 16+ | 20 LTS recommended |
