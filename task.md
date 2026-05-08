# Project Sentinel - Document Creation Tasks

- [x] Create .gitignore
- [x] Initialize git repository
- [x] Add remote origin
- [x] Stage all files
- [x] Commit changes
- [x] Push to GitHub
- [x] Implementation Plan (JSON)
- [x] AI Skills (.md in AI Skills folder)
- [x] Design Document
- [x] Tech Stack Requirements Document
- [x] Phase 2 components (FastAPI server, LangGraph state, constraint engine, webhook dispatcher, pipeline worker)
- [x] Phase 3 implementation (Express backend, React frontend with venue map, volunteer simulation, styling)
- [ ] Create `tests/test_layer3.py` for Socket.io event reception
- [ ] Create `tests/test_volunteer_assignment.py` for closest‑volunteer logic
- [ ] Create `tests/test_alert_expiration.py` for alert clearance after density drop
- [ ] Create `tests/test_rate_limiting.py` for alert cooldown enforcement
- [ ] Create `tests/performance_test.py` for latency verification
- [x] Project execution and live webcam integration
- [/] Integrate video feed (stage video + webcam) into dashboard
  - [x] Implement MJPEG streaming in `server.py`
  - [x] Create `VideoFeeds.jsx` component
  - [x] Integrate into `App.jsx`
  - [x] Standardize ports (Node on 3001) and fix CORS
  - [x] Verification on live dashboard

# Phase 2 - ReID and Threat Detection
- [x] Upgrade tracker to BoT-SORT for Person Re-Identification
- [x] Train custom YOLO model for restricted items (guns, etc.) (Script ready)
- [x] Integrate threat detection model into pipeline
- [x] Trigger Red Siren alerts on Server Layer 2
- [x] Implement flashing Red Siren UI in frontend
