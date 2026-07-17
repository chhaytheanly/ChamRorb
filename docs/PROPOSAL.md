# Internship Academic Proposal

**Title:** Real-Time Fastener Counting System for Industrial Production Lines on NVIDIA Jetson Edge Devices

**Intern:** Chhaythean LY
**University / Program:** Institute of Technology of Cambodia — Applied Mathematics and Statistics
**Supervisor:** Dr. HAS Sothea
**Company / Host Lab:** AI Farm Robotics Factory
**Internship Period:** [01/07/2026] — [30/09/2026]

---

## 1. Problem Statement

Manual counting of fasteners (bolts, nuts, screws) on assembly lines is slow, error-prone, and does not scale. Existing manual or semi-automated methods lack real-time feedback, historical traceability, and integration with production monitoring systems.

This internship proposes to build **PyFarm Jetson**, an industrial-grade, real-time fastener counting system running on NVIDIA Jetson edge hardware. The system automates detection, tracking, and counting of fasteners directly at the production line, with session management, live monitoring, and persistent data storage.

## 2. Objectives

1. Design a real-time computer-vision pipeline (detection + tracking + counting) deployable on edge hardware.
2. Implement an event-driven architecture that decouples high-speed vision inference from data persistence.
3. Deliver a full-stack system: Python vision engine, Node.js/Express API, PostgreSQL storage, and a React dashboard.
4. Validate counting accuracy and system throughput (FPS) on representative fastener footage.

## 3. Proposed Solution & Architecture

The system is split into two decoupled components communicating over **Redis Pub/Sub**:

- **Python Vision Engine** — camera acquisition, YOLO detection, ByteTrack tracking, polygon zone counting.
- **Node.js (Express) API** — session management, PostgreSQL persistence (Prisma ORM), WebSocket streaming.
- **React Dashboard** — live monitoring, session table, health metrics, event log.

```
+----------------------+
|   Admin Dashboard    |
|   (React / Next.js)  |
+----------+-----------+
           | REST + WebSocket
+----------v-----------+
|    Express.js API    |
| Session Mgmt | PostgreSQL (Prisma) | Redis Sub | WebSocket |
+----------+-----------+
           | Redis Pub/Sub (counter.events / counter.control)
+----------v-----------+
| Python Vision Engine |
| RealSense | YOLO | ByteTrack | Zone Counter | Redis Pub |
+----------------------+
```

### 3.1 ML Pipeline

1. **Camera** (`camera/realsense.py`): Intel RealSense D400 RGB stream (1280×720 @ 30 FPS), with warmup frames and timeout handling.
2. **Preprocessing** (`detector/preprocess/`): optional grayscale, downscaling, adaptive resize; OBB→AABB conversion.
3. **Detection** (`detector/engine/ultralytics.py`): YOLOv8 exported to ONNX (`pyfarm_detection_v1.onnx`), conf 0.60, IoU 0.45, img_size 1024. RT-DETR alternative provided.
4. **Postprocessing** (`detector/preprocess/postprocess.py`): area + aspect-ratio filtering, conversion to Supervision `Detections`.
5. **Tracking** (`trackers/byte_track.py`): ByteTrack with track-activation 0.55, lost-buffer 15, match threshold 0.70.
6. **Counting** (`counter/zone.py`): custom `ZoneCounter` finite-state machine (`outside → inside → counted`). Count increments when an object exits the zone after staying ≥ `min_track_frames` (3). Three strategies supported: zone, line, polygon.

### 3.2 Software Engineering

- Abstract base classes (`BaseDetector`, `BaseEngine`, `BaseCounter`) for pluggability.
- Factory pattern (`build_detector`) and singleton `RuntimeState` for runtime context.
- Pydantic-validated YAML config (`configs/`) externalizes all pipeline parameters.
- Graceful degradation on camera/Redis disconnect; headless mode for Jetson deployment.

### 3.3 Data Flow

```
Camera → Preprocess → YOLO → Postprocess → ByteTrack → ZoneCounter
  → (session active) CountEvent → Redis counter.events
  → API: persist PostgreSQL + broadcast WebSocket
Control: API session_start/stop → Redis counter.control → RuntimeState
```

### 3.4 Database (PostgreSQL + Prisma)

- `Session` (UUID, name, operator, status, totalCount, times)
- `CountEvent` (sessionId FK, trackId, value, bbox)
- `SystemHealth` (fps, camera, timestamp)
- `User` / `Role` with JWT auth and RBAC.

## 4. Methodology

1. **Literature & Model Selection** — YOLOv8 (Redmon et al. 2016; Ultralytics) for speed/accuracy balance; ByteTrack (Zhang et al. 2022) for occlusion-robust tracking.
2. **Pipeline Implementation** — modular Python engine with config-driven parameters.
3. **Backend & Frontend** — Express + Prisma + WebSocket; React + shadcn/ui + TanStack Query + Recharts.
4. **Edge Deployment** — Docker Compose (PostgreSQL, Redis), headless Python on Jetson, nginx reverse proxy.
5. **Validation** — video-file testing, Redis CLI simulation, FPS and count-accuracy measurement.

## 5. Expected Outcomes

- Working real-time counter on Jetson with live dashboard.
- Session-based count persistence and reconciliation against database totals.
- Documented architecture and validation metrics (FPS, inference time, detection/track counts).

## 6. Timeline (Indicative)

| Phase | Activity | Weeks |
|-------|----------|-------|
| 1 | Literature review, environment setup | 1–2 |
| 2 | Vision pipeline (detect + track + count) | 3–5 |
| 3 | API + database + Redis bridge | 6–8 |
| 4 | Dashboard + auth | 9–10 |
| 5 | Edge deployment + validation | 11–12 |
| 6 | Report writing | 13 |

## 7. References

- Redmon et al., "You Only Look Once: Unified, Real-Time Object Detection" (2016)
- Zhang et al., "ByteTrack: Multi-Object Tracking by Associating Every Detection Box" (ECCV 2022)
- Ultralytics YOLOv8 Documentation
- Xu et al., "RT-DETR: DETRs Beat YOLOs on Real-time Object Detection" (2024)
- Hohpe & Woolf, "Enterprise Integration Patterns" (2004) — Redis Pub/Sub decoupling
- Redis Pub/Sub, Prisma, NVIDIA Jetson, Intel RealSense SDK documentation

---

*Note: Replace bracketed `[...]` fields with your personal/academic details before submission.*
