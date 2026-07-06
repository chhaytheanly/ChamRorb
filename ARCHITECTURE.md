# PyFarm Jetson — Architecture Document

> **Project Theme:** Combining Dynamics Machine Learning Pipeline Algorithms and Implementation, Software Engineering, and Empirical Validation
>
> **System:** Industrial-Grade Real-Time Fastener Counting System for NVIDIA Jetson
>
> **Version:** 0.0.1

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [System Architecture](#2-system-architecture)
3. [Project Structure](#3-project-structure)
4. [ML Pipeline Components](#4-ml-pipeline-components)
5. [Software Engineering Structure](#5-software-engineering-structure)
6. [Data Flow](#6-data-flow)
7. [Key Modules and Their Interactions](#7-key-modules-and-their-interactions)
8. [Configuration System](#8-configuration-system)
9. [API Reference](#9-api-reference)
10. [WebSocket Protocol](#10-websocket-protocol)
11. [Database Schema](#11-database-schema)
12. [Literature Review Approach](#12-literature-review-approach)
13. [Environment Setup](#13-environment-setup)
14. [Methodology](#14-methodology)
15. [Testing & Validation](#15-testing--validation)
16. [Future Enhancements](#16-future-enhancements)

---

## 1. Project Overview

PyFarm Jetson is an **industrial-grade, real-time fastener counting system** built for NVIDIA Jetson edge devices. It combines:

- **Computer Vision**: YOLO-based object detection for identifying fasteners (bolts, nuts, screws) on a production line
- **Multi-Object Tracking**: ByteTrack for persistent object identity across frames
- **Zone-Based Counting**: Polygon/line crossing logic for accurate count accumulation
- **Event-Driven Architecture**: Redis Pub/Sub decouples the real-time vision pipeline from the data persistence layer
- **Full-Stack Dashboard**: React + shadcn UI for real-time monitoring and session management
- **Role-Based Access Control**: JWT-authenticated admin dashboard

The system solves the problem of **manual fastener counting on assembly lines**, providing automated, real-time counting with session management, historical data persistence, and live monitoring capabilities.

---

## 2. System Architecture

```
+---------------------------------------------------------------------+
|                         ADMIN DASHBOARD                              |
|                   React + TypeScript + shadcn/ui                     |
|                  Vite + TanStack Query + Recharts                    |
+----------------------------------+----------------------------------+
                                   |
                     REST API + WebSocket (ws://)
                                   |
+----------------------------------v----------------------------------+
|                       EXPRESS.JS API SERVER                          |
|  +------------------+  +------------------+  +--------------------+  |
|  | Auth Controller  |  | Session Service  |  |  WebSocket Gateway |  |
|  | JWT Middleware   |  | Event Service    |  |  (ws library)      |  |
|  +------------------+  +------------------+  +--------------------+  |
|  +------------------+  +------------------+                          |
|  | User Service     |  | Redis Service    |                          |
|  +------------------+  +------------------+                          |
|  +------------------------------------------------------------------+|
|  |                     PostgreSQL (Prisma ORM)                      ||
|  +------------------------------------------------------------------+|
+----------------------------------+----------------------------------+
                                   |
                          Redis Pub/Sub
                    CHANNEL: counter.events
                    CHANNEL: counter.control
                                   |
+----------------------------------v----------------------------------+
|                      PYTHON VISION ENGINE                           |
|  +------------+  +----------+  +-----------+  +------------------+  |
|  | RealSense  |  | YOLO     |  | ByteTrack |  | Zone/Line/       |  |
|  | Camera     |->| Detector |->| Tracker   |->| Polygon Counter  |  |
|  +------------+  +----------+  +-----------+  +------------------+  |
|  +------------+  +----------+  +-----------+                        |
|  | Preprocess |  | Postproc  |  | Redis    |                        |
|  | (resize,   |  | (filter,  |  | Publisher|                        |
|  |  grayscale)|  |  convert) |  |          |                        |
|  +------------+  +----------+  +-----------+                        |
+---------------------------------------------------------------------+
```

### Design Principles

1. **Decoupling**: The Python vision engine and Node.js API communicate exclusively through Redis Pub/Sub. The vision engine never blocks on database or network operations.
2. **Singleton Runtime State**: `RuntimeState` is a thread-safe singleton that holds the active session context and listens for control messages from the API.
3. **Pluggable Components**: Detector engines, counter modes, and camera sources follow abstract base classes, making the system extensible.
4. **Config-Driven**: All ML pipeline parameters (confidence, IoU, tracking thresholds, polygon geometry) are externalized to YAML configuration files.
5. **Real-Time First**: WebSocket gateway pushes all events to connected frontend clients instantly, enabling live monitoring without polling.

---

## 3. Project Structure

```
pyfarm_jetson/
|
|-- main.py                          # Python entry point - inference loop
|-- pyproject.toml                   # Python project metadata + dependencies
|-- README.md                        # Full system documentation
|-- ARCHITECTURE.md                  # This document
|-- .gitignore                       # Git ignore rules
|-- .python-version                  # Python version (3.12)
|-- docker-compose.yml               # PostgreSQL + pgAdmin + Redis services
|-- uv.lock                          # Python dependency lock file
|
|-- camera/                          # Camera abstraction layer
|   |-- __init__.py
|   |-- realsense.py                 # Intel RealSense D400 camera driver
|
|-- configs/                         # YAML configuration files
|   |-- schema.py                    # Pydantic validation schemas
|   |-- camera.yaml                  # Camera resolution, FPS, exposure
|   |-- detector.yaml                # Model path, confidence, device, IoU
|   |-- tracker.yaml                 # ByteTrack parameters
|   |-- counter.yaml                 # Counting mode + polygon/line geometry
|   |-- logging.yaml                 # Logging configuration
|
|-- counter/                         # Counting strategy implementations
|   |-- base.py                      # Abstract BaseCounter class
|   |-- zone.py                      # Custom polygon zone counter (primary)
|   |-- line.py                      # Supervision LineZone counter
|   |-- polygon.py                   # Supervision PolygonZone counter
|
|-- detector/                        # Detection pipeline
|   |-- base.py                      # Abstract BaseDetector class
|   |-- detector.py                  # Main Detector wrapper (pre + infer + post)
|   |-- factory.py                   # Detector builder from config
|   |-- engine/
|   |   |-- base.py                  # Abstract BaseEngine class
|   |   |-- ultralytics.py           # Ultralytics YOLO inference engine
|   |-- preprocess/
|   |   |-- preprocess.py            # Image preprocessing (grayscale, downscale)
|   |   |-- postprocess.py           # Detection filtering (area, aspect ratio)
|   |   |-- obb_to_aabb.py           # Oriented BB to axis-aligned BB converter
|
|-- trackers/                        # Multi-object tracking
|   |-- byte_track.py                # ByteTrack wrapper via Supervision
|
|-- events/                          # Redis event publishing
|   |-- __init__.py
|   |-- schemas.py                   # CountEvent, HealthEvent dataclasses
|   |-- publisher.py                 # RedisPublisher (publishes to counter.events)
|
|-- state/                           # Runtime state management
|   |-- __init__.py
|   |-- runtime.py                   # RuntimeState singleton + Redis subscriber
|
|-- utils/                           # Utility modules
|   |-- logger.py                    # Structured logging setup
|   |-- fps.py                       # Exponential moving average FPS counter
|   |-- color.py                     # ANSI terminal color constants
|
|-- models/                          # Trained model weights
|   |-- pyfarm_detection_v1.onnx     # Primary ONNX model (38 MB)
|   |-- rt_detr_v0.onnx              # RT-DETR alternative model (131 MB)
|
|-- api/                             # Node.js/Express REST API
|   |-- .env                         # DATABASE_URL, JWT_SECRET
|   |-- package.json                 # Dependencies
|   |-- tsconfig.json                # TypeScript configuration
|   |-- index.ts                     # Entry placeholder
|   |-- prisma/
|   |   |-- schema.prisma            # Database schema (Session, CountEvent, etc.)
|   |   |-- migrations/              # Prisma migrations
|   |-- src/
|   |   |-- server.ts                # HTTP + WebSocket server entry point
|   |   |-- app.ts                   # Express app with routes + CORS
|   |   |-- db/
|   |   |   |-- prisma.ts            # PrismaClient singleton
|   |   |   |-- seed/
|   |   |       |-- index.ts         # Database seeder (roles + users)
|   |   |-- modules/
|   |   |   |-- websocket.ts         # WebSocketService (broadcast to clients)
|   |   |   |-- routes/
|   |   |   |   |-- session.routes.ts # CRUD session endpoints
|   |   |   |   |-- auth.routes.ts    # Login endpoint
|   |   |   |   |-- user.routes.ts    # User management (admin only)
|   |   |   |-- controllers/
|   |   |   |   |-- auth.controller.ts
|   |   |   |   |-- user.controller.ts
|   |   |   |-- services/
|   |   |   |   |-- session.service.ts # Session CRUD + count increment
|   |   |   |   |-- event.service.ts   # CountEvent + SystemHealth persistence
|   |   |   |   |-- auth.service.ts    # Login with bcrypt + JWT
|   |   |   |   |-- user.service.ts    # User CRUD
|   |   |   |   |-- jwt.service.ts     # JWT generation + verification
|   |   |   |   |-- redis.service.ts   # Redis Pub/Sub bridge
|   |   |   |-- middlewares/
|   |   |       |-- auth.middleware.ts # authenticateAdmin middleware
|   |   |-- types/
|   |   |   |-- user.ts               # User type definition
|   |   |-- utils/
|   |       |-- color.ts              # Console color printing
|
|-- web/                              # React + TypeScript frontend
|   |-- .env                          # VITE_API_URL, VITE_API_BASE_URL
|   |-- package.json                  # Dependencies
|   |-- vite.config.ts                # Vite build configuration
|   |-- index.html                    # HTML entry point
|   |-- components.json               # shadcn/ui configuration
|   |-- eslint.config.js              # ESLint configuration
|   |-- src/
|   |   |-- main.tsx                  # React entry point
|   |   |-- App.tsx                   # Route definitions
|   |   |-- index.css                 # Tailwind CSS + shadcn theme variables
|   |   |-- types/index.ts            # TypeScript type definitions
|   |   |-- lib/
|   |   |   |-- utils.ts              # cn() utility (clsx + tailwind-merge)
|   |   |   |-- utils/image.ts        # Image URL helper
|   |   |-- services/
|   |   |   |-- session.ts            # Session API client
|   |   |   |-- auth.ts               # Auth API client + JWT decode
|   |   |-- hooks/
|   |   |   |-- useSessions.ts        # React Query hooks for sessions
|   |   |   |-- use-mobile.ts         # Mobile breakpoint detection
|   |   |-- providers/
|   |   |   |-- ThemeProvider.tsx      # Dark/light/system theme
|   |   |   |-- AuthProvider.tsx       # JWT auth state management
|   |   |   |-- WebSocketProvider.tsx  # WebSocket connection + event stream
|   |   |-- pages/
|   |   |   |-- LoginPage.tsx          # Login form
|   |   |   |-- DashboardPage.tsx      # KPI cards + charts
|   |   |   |-- SessionsPage.tsx       # Session data table (TanStack)
|   |   |   |-- LiveMonitorPage.tsx    # Camera feed + live metrics
|   |   |   |-- EventsPage.tsx         # Event log table + CSV export
|   |   |   |-- HealthPage.tsx         # System health indicators + FPS chart
|   |   |   |-- SettingsPage.tsx       # Pipeline configuration form
|   |   |-- components/
|   |   |   |-- ProtectedRoute.tsx     # Auth guard wrapper
|   |   |   |-- ModeToggle.tsx         # Dark mode toggle
|   |   |   |-- layout/
|   |   |   |   |-- Layout.tsx         # Main layout (sidebar + navbar + content)
|   |   |   |   |-- AppSidebar.tsx     # Collapsible sidebar navigation
|   |   |   |   |-- TopNavbar.tsx      # Top navigation bar
|   |   |   |-- common/
|   |   |   |   |-- MetricCard.tsx     # KPI metric card
|   |   |   |   |-- StatusBadge.tsx    # Status indicator badge
|   |   |   |   |-- PageHeader.tsx     # Page title + actions
|   |   |   |   |-- SessionDialog.tsx  # New session dialog
|   |   |   |   |-- ConfirmDialog.tsx  # Confirmation dialog
|   |   |   |-- ui/                    # 26 shadcn/ui components
|   |   |       |-- (button, card, table, dialog, form, select, etc.)
|
|-- docker/
|   |-- Dockerfile.dev               # (empty - development Dockerfile placeholder)
|   |-- Dockerfile.prod              # (empty - production Dockerfile placeholder)
|
|-- nginx/
|   |-- nginx.d.conf                 # Reverse proxy config (API -> frontend)
|
|-- redis_data/                      # Redis append-only file persistence
|-- storage/                         # Debug frame captures (gitignored)
|-- .venv/                           # Python virtual environment
```

---

## 4. ML Pipeline Components

### 4.1 Data Ingestion (Camera)

**Module:** `camera/realsense.py`
**Class:** `RealSenseCamera`
**Config:** `configs/camera.yaml`

The camera layer abstracts the Intel RealSense D400 series camera using the `pyrealsense2` SDK. Key features:

- **Stream Configuration**: RGB color stream at configurable resolution (default 1280x720) and frame rate (default 30 FPS)
- **Sensor Control**: Auto-exposure, auto-white-balance, manual exposure, and gain settings via `rs.option` flags
- **Frame Acquisition**: Uses `poll_for_frames()` to drain the frame buffer and return the latest frame, preventing latency buildup
- **Warmup Frames**: Configurable number of frames to discard during camera initialization (default 15)
- **Timeout Handling**: Returns `None` on frame timeout (5 second timeout), enabling graceful degradation

The `create_camera()` factory function in `main.py` currently supports the RealSense source. The system is designed to support additional camera types (mock camera for testing, OpenCV webcam, video file).

### 4.2 Preprocessing

**Module:** `detector/preprocess/preprocess.py`
**Class:** `Preprocessor`

The preprocessor applies configurable transformations before inference:

1. **Grayscale Conversion** (`use_grayscale`): Converts BGR to grayscale and replicates across 3 channels.
2. **Downscaling** (`use_downscale`): Halves the image dimensions using `INTER_LINEAR` interpolation.
3. **Tiling** (`enable_tiling`): Placeholder for tiled inference on large images (config includes `tile_overlap_ratio`).

The `infer_width` parameter in `Detector.predict()` performs adaptive downscaling: if the frame width exceeds a threshold, it resizes proportionally before preprocessing, and the resulting detections are scaled back to original coordinates.

### 4.3 Object Detection (YOLO)

**Module:** `detector/engine/ultralytics.py`
**Class:** `UltralyticsEngine`
**Config:** `configs/detector.yaml`

The detection engine wraps Ultralytics YOLO (v8+) for inference:

- **Model Loading**: Loads ONNX format models from the `models/` directory
- **Inference Parameters**: Confidence threshold (default 0.60), IoU threshold for NMS (default 0.45), input image size (default 1024)
- **Output Format**: Returns `(xyxy, confidence, class_id)` as numpy arrays extracted from `r.boxes`
- **Empty Handling**: Returns empty arrays when no boxes are detected

**Available Models:**
- `pyfarm_detection_v1.onnx` (38 MB) — Primary detection model
- `rt_detr_v0.onnx` (131 MB) — RT-DETR transformer-based model (alternative)

The engine architecture is designed with an abstract `BaseEngine` class, allowing future integration of TensorRT, ONNX Runtime, or custom C++ inference backends.

### 4.4 Postprocessing

**Module:** `detector/preprocess/postprocess.py`
**Class:** `Postprocessor`

After inference, the postprocessor filters detections:

1. **Minimum Area Filter** (`min_area`): Removes detections with bounding box area below threshold (default 300 px^2).
2. **Aspect Ratio Filter** (`max_aspect`): Removes overly elongated boxes (default max ratio 4.0).
3. **Output Formatting**: Converts raw arrays into Supervision `sv.Detections` objects.

**Module:** `detector/preprocess/obb_to_aabb.py`
**Class:** `OBB` / `AABB`

Provides oriented bounding box (OBB) to axis-aligned bounding box (AABB) conversion for models that output rotated rectangles.

### 4.5 Multi-Object Tracking (ByteTrack)

**Module:** `trackers/byte_track.py`
**Class:** `ByteTrackWrapper`
**Config:** `configs/tracker.yaml`

ByteTrack is a high-performance multi-object tracker that handles occlusions and re-identification:

- **Track Activation Threshold** (0.55): Minimum detection confidence to initialize a new track
- **Lost Track Buffer** (15): Number of frames to keep a track alive after it disappears
- **Minimum Matching Threshold** (0.70): IoU threshold for matching detections to existing tracks
- **Frame Rate** (30): Expected frame rate for motion-based prediction

### 4.6 Counting Logic

The system supports three counting strategies, selected via `configs/counter.yaml`:

#### ZoneCounter (Primary)
**Module:** `counter/zone.py`
**Class:** `ZoneCounter`

Custom polygon zone counter with state machine per tracked object:

- **States**: `outside` -> `inside` -> `counted`
- **Transition Logic**:
  1. Object center enters polygon -> state becomes `inside`, records `entered_frame`
  2. Object center exits polygon -> checks `min_track_frames` requirement
  3. If duration >= `min_track_frames` (default 3), count increments and state becomes `counted`
  4. If duration < `min_track_frames`, state resets to `outside`
- **Session Gating**: Counts only when `RuntimeState.running == True` and an active session exists
- **Redis Publishing**: Publishes `CountEvent` to Redis when counting under an active session
- **Cleanup**: Removes `counted` or long-missing tracks (30+ frames) to prevent memory leaks

#### LineCounter
**Module:** `counter/line.py`
**Class:** `LineCounter`

Uses Supervision's `sv.LineZone` for line-crossing counting. Increments count when an object crosses a defined line segment.

#### PolygonCounter
**Module:** `counter/polygon.py`
**Class:** `PolygonCounter`

Uses Supervision's `sv.PolygonZone` for polygon-based counting. Counts objects whose center falls within the polygon.

### 4.7 Inference Engine Abstraction

The detection pipeline follows a layered abstraction:

```
BaseEngine (ABC)           <- Abstract inference interface
    |
    +-- UltralyticsEngine  <- YOLO via Ultralytics
    +-- TensorRTEngine     <- (future) TensorRT optimized
    +-- RTDETREngine       <- (future) RT-DETR direct
    +-- ONNXEngine         <- (future) ONNX Runtime

BaseDetector (ABC)         <- Abstract detector interface
    |
    +-- Detector           <- Main detector (Preprocessor + Engine + Postprocessor)
```

The `factory.py` module builds the detector from configuration, creating the appropriate engine and wiring it with pre/post processors.

---

## 5. Software Engineering Structure

### 5.1 Python Vision Engine

**Language:** Python >= 3.12
**Package Manager:** `uv` (recommended) or `pip`
**Dependencies:** See `pyproject.toml`

| Package | Version | Purpose |
|---------|---------|---------|
| `ultralytics` | >=8.4.79 | YOLO model loading and inference |
| `supervision` | >=0.29.1 | ByteTrack tracking, annotations |
| `opencv-python` | >=4.10.0 | Image processing and GUI display |
| `pyrealsense2` | >=2.58.2 | Intel RealSense camera SDK |
| `numpy` | >=2.5.0 | Array operations |
| `pyyaml` | >=6.0.3 | YAML config file parsing |
| `pydantic` | >=2.13.4 | Config schema validation |
| `redis` | >=8.0.1 | Redis Pub/Sub client |

**Entry Point:** `main.py`

The vision engine runs an infinite loop:
1. Capture frame from camera
2. Run inference every N frames (`infer_every` parameter)
3. Update ByteTrack tracker
4. Process through counter (zone/line/polygon)
5. Annotate frame with bounding boxes, count, FPS, inference time
6. Display or save frame (headless mode)
7. Publish health events every 50 frames

**CLI Arguments:**
- `--headless`: Run without GUI (production mode on Jetson)
- `--conf`: Override confidence threshold
- `--zone`: Override polygon zone coordinates
- `--source`: Camera source (`realsense`, integer webcam index, or video file path)

### 5.2 Node.js/Express API

**Language:** TypeScript >= 6.0
**Runtime:** Bun (recommended) or Node.js >= 18
**Dependencies:** See `api/package.json`

| Package | Purpose |
|---------|---------|
| `express` | HTTP server framework |
| `ws` | WebSocket server |
| `redis` | Redis Pub/Sub client |
| `@prisma/client` | Database ORM |
| `bcrypt` | Password hashing |
| `jsonwebtoken` | JWT authentication |
| `uuid` | Session ID generation |
| `cors` | Cross-origin resource sharing |

**Architecture:**

```
server.ts (entry)
    |
    +-- app.ts (Express app, middleware, routes)
    |   |
    |   +-- /auth/*       -> AuthRoutes -> AuthController -> AuthService
    |   +-- /users/*      -> UserRoutes -> UserController -> UserService
    |   +-- /session/*    -> SessionRoutes -> SessionService
    |
    +-- WebSocketService (broadcasts Redis events to browser clients)
    |
    +-- RedisService (subscribes to counter.events, publishes to counter.control)
```

**Service Layer:**
- `RedisService`: Manages Redis connections. Listens on `counter.events` for count/health events. Publishes session start/stop commands on `counter.control`.
- `SessionService`: CRUD operations on Session model. `incrementCount()` atomically updates the total.
- `EventService`: Inserts CountEvent and SystemHealth records into PostgreSQL.
- `AuthService`: Authenticates users via bcrypt + JWT. Admin-only access.
- `UserService`: User listing and deletion (admin protected).
- `JwtService`: Token generation (1-day expiry) and verification.

**Middleware:**
- `authenticateAdmin`: Extracts JWT from `Authorization: Bearer <token>`, verifies role is `admin`, attaches decoded user to `req.user`.

**Routes:**

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/auth/login` | No | Login with email + password |
| GET | `/users/` | Admin | List all users |
| GET | `/users/:id` | Admin | Get user by ID |
| DELETE | `/users/:id` | Admin | Delete user |
| GET | `/session/` | No | List all sessions |
| POST | `/session/start` | No | Create and start session |
| POST | `/session/stop` | No | Stop session |
| GET | `/session/:id` | No | Get session with events + health |
| DELETE | `/session/:id` | No | Delete session |

### 5.3 React/TypeScript Frontend

**Language:** TypeScript, React 19
**Build Tool:** Vite 8
**UI Framework:** shadcn/ui (Radix primitives + Tailwind CSS v4)
**State/Data:** TanStack Query (React Query), WebSocket Provider

**Key Libraries:**
- `@tanstack/react-table` — Data tables with sorting, filtering, pagination
- `@tanstack/react-query` — Server state management, caching, mutations
- `react-hook-form` + `zod` — Form validation
- `recharts` — Charts (AreaChart for FPS timeline, count events)
- `sonner` — Toast notifications
- `lucide-react` — Icon library
- `date-fns` — Date formatting
- `react-router-dom` — Client-side routing

**Page Structure:**

| Route | Page | Description |
|-------|------|-------------|
| `/login` | LoginPage | Email/password authentication |
| `/` | DashboardPage | KPI cards, count chart, recent sessions |
| `/sessions` | SessionsPage | Full session table with CRUD |
| `/live` | LiveMonitorPage | Camera feed placeholder, live metrics, event stream |
| `/events` | EventsPage | Event log table with CSV export |
| `/health` | HealthPage | System health indicators, FPS timeline |
| `/settings` | SettingsPage | Pipeline config form |

**Provider Hierarchy:**
```
ThemeProvider -> QueryClientProvider -> AuthProvider -> WebSocketProvider -> BrowserRouter -> App
```

### 5.4 Event-Driven Communication (Redis Pub/Sub)

Redis serves as the message broker between the Python vision engine and the Node.js API.

**Channels:**

| Channel | Direction | Purpose |
|---------|-----------|---------|
| `counter.events` | Python -> API | Count events, health metrics |
| `counter.control` | API -> Python | Session start/stop commands |

**Published by Python Vision Engine:**

**CountEvent** (on each fastener count):
```json
{
  "type": "count",
  "sessionId": "uuid",
  "count": 1,
  "trackId": 45,
  "timestamp": 1751445600.123
}
```

**HealthEvent** (every ~50 frames):
```json
{
  "type": "health",
  "fps": 41.2,
  "camera": true,
  "gpuTemperature": 0.0,
  "cpuTemperature": 0.0
}
```

**Published by API:**

**SessionStarted** (when user starts a session):
```json
{
  "type": "session_started",
  "sessionId": "uuid",
  "name": "Bolt Run A"
}
```

**SessionStopped** (when user stops a session):
```json
{
  "type": "session_stopped",
  "sessionId": "uuid"
}
```

**Flow:**
```
Python: detect -> track -> count -> publish count/health to counter.events
API:    subscribe counter.events -> broadcast via WebSocket -> persist to PostgreSQL
API:    user starts session -> publish session_started to counter.control -> update DB
Python: subscribe counter.control -> update RuntimeState -> begin/stop counting
```

### 5.5 Database Layer (PostgreSQL + Prisma)

**ORM:** Prisma 5.21.1
**Database:** PostgreSQL 16

**Schema (5 models):**

```
Session (1) ---< (N) CountEvent
Session (1) ---< (N) SystemHealth
Role (1) ---< (N) User
```

**Sessions Table:**
| Column | Type | Default | Description |
|--------|------|---------|-------------|
| id | UUID (PK) | uuid() | Unique session identifier |
| name | VARCHAR | - | Product/session name |
| operator | VARCHAR? | null | Operator name |
| status | VARCHAR | "running" | "running" or "stopped" |
| startTime | TIMESTAMP | now() | Session start |
| endTime | TIMESTAMP? | null | Session stop |
| totalCount | INT | 0 | Accumulated fastener count |

**CountEvents Table:**
| Column | Type | Default | Description |
|--------|------|---------|-------------|
| id | BIGINT (PK) | autoincrement | Event ID |
| sessionId | UUID (FK) | - | Reference to Session |
| trackId | INT | - | ByteTrack object ID |
| eventType | VARCHAR | - | Always "count" |
| value | INT | 1 | Count increment |
| timestamp | TIMESTAMP | now() | Event time |
| x1, y1, x2, y2 | FLOAT? | null | Bounding box coords |

**SystemHealth Table:**
| Column | Type | Default | Description |
|--------|------|---------|-------------|
| id | BIGINT (PK) | autoincrement | Record ID |
| sessionId | UUID? (FK) | null | Reference to Session |
| fps | FLOAT | - | Current FPS |
| camera | BOOLEAN | - | Camera connected? |
| timestamp | TIMESTAMP | now() | Record time |

**Users Table:** id, username (unique), email (unique), password (bcrypt), roleId (FK)
**Roles Table:** id, name (unique), description

**Seed Data:**
| Username | Email | Password | Role |
|----------|-------|----------|------|
| admin | admin@aifarm.io | admin123 | admin |
| tech | tech@aifarm.io | tech123 | operator |
| guest | guest@aifarm.io | guest123 | viewer |

### 5.6 Infrastructure & Deployment

**Containerization:** Docker Compose for database services
**Reverse Proxy:** nginx for production (API -> frontend path routing)
**Target Device:** NVIDIA Jetson (Orin NX, Xavier NX, Nano) with CUDA >= 11.8

**Production Deployment:**
```bash
docker compose up -d           # PostgreSQL + pgAdmin + Redis
python main.py --headless      # Vision engine
bun run src/server.ts          # API server
```

**Nginx Configuration** (`nginx/nginx.d.conf`):
```
/ -> serves static frontend
/api/ -> proxy_pass to http://localhost:8000
```

---

## 6. Data Flow

### Complete Data Flow Through the System

```
Step 1: CAMERA CAPTURE
  RealSenseCamera.get_frame()
  -> Returns: np.ndarray (H x W x 3) BGR image

Step 2: ADAPTIVE DOWNSIZE (if infer_width > 0)
  Detector.predict() resizes if frame width > infer_width
  -> Scale factor stored for coordinate correction

Step 3: PREPROCESSING
  Preprocessor.process(frame)
  - Optional: grayscale conversion
  - Optional: 2x downscale
  -> Returns: processed np.ndarray

Step 4: INFERENCE
  UltralyticsEngine.infer(processed_frame)
  - Runs YOLO model with configured conf/iou/img_size
  -> Returns: (xyxy, confidence, class_id) numpy arrays

Step 5: POSTPROCESSING
  Postprocessor.process(xyxy, confidence, class_id)
  - Filter by min_area (>= 300 px^2)
  - Filter by max_aspect (<= 4.0)
  - Convert to sv.Detections
  - Scale coordinates back if adaptive downsize was applied
  -> Returns: sv.Detections

Step 6: TRACKING
  ByteTrackWrapper.update(detections)
  - Assigns persistent tracker_id to each detection
  -> Returns: sv.Detections with tracker_id populated

Step 7: COUNTING
  ZoneCounter.update(tracks)
  For each tracked object:
    a. Compute center point (cx, cy)
    b. Test if center is inside polygon (cv2.pointPolygonTest)
    c. State machine: outside -> inside -> counted
    d. If counted and session active:
       - Increment total_count
       - Publish CountEvent to Redis
       - API receives, broadcasts via WebSocket, saves to PostgreSQL
  -> Returns: delta count (int)

Step 8: ANNOTATION
  ZoneCounter.annotate(frame, tracks)
  - Draw polygon zone
  - Draw bounding boxes for each track
  - Draw center points (green=inside, red=outside)
  - Draw track ID and state text

Step 9: DISPLAY/PUBLISH
  - OSD text: Count, FPS, Inference time, Track count, Session name
  - Every 50 frames: publish HealthEvent via Redis
  - GUI mode: cv2.imshow()
  - Headless mode: save debug frame every 150 frames

Step 10: API -> FRONTEND
  RedisService receives count/health events
  - WebSocketService.broadcast() sends to all connected clients
  - EventService persists to PostgreSQL
  - SessionService.incrementCount() updates session total
```

### Control Flow (Reverse Direction)

```
User clicks "Start Session" in Dashboard
  -> POST /session/start { name, operator }
  -> SessionService.createSession() creates DB record
  -> RedisService.publishSessionStarted() sends to counter.control
  -> Python RuntimeState receives message
  -> Sets running=True, active_session_id
  -> Next frame processing will begin counting

User clicks "Stop Session"
  -> POST /session/stop { sessionId }
  -> SessionService.stopSession() updates DB (status=stopped, endTime=now)
  -> RedisService.publishSessionStopped() sends to counter.control
  -> Python RuntimeState sets running=False, clears session
  -> Counting paused
```

---

## 7. Key Modules and Their Interactions

### Python Core Modules

| Module | Key Classes/Functions | Dependencies | Role |
|--------|----------------------|--------------|------|
| `main.py` | `main()`, `load_config()`, `create_camera()` | All modules | Application entry point |
| `camera/realsense.py` | `RealSenseCamera` | `pyrealsense2` | Camera driver |
| `configs/schema.py` | `CameraConfig`, `DetectorConfig`, etc. | `pydantic` | Config validation |
| `detector/base.py` | `BaseDetector` | `abc` | Abstract detector |
| `detector/detector.py` | `Detector` | Preprocessor, Postprocessor, engine | Pipeline coordinator |
| `detector/factory.py` | `build_detector()` | Detector, UltralyticsEngine | Detector construction |
| `detector/engine/base.py` | `BaseEngine` | `abc` | Abstract engine |
| `detector/engine/ultralytics.py` | `UltralyticsEngine` | `ultralytics.YOLO` | YOLO inference |
| `detector/preprocess/preprocess.py` | `Preprocessor` | `cv2`, numpy | Image preprocessing |
| `detector/preprocess/postprocess.py` | `Postprocessor` | numpy, `sv.Detections` | Detection filtering |
| `trackers/byte_track.py` | `ByteTrackWrapper` | `sv.ByteTrack` | Multi-object tracking |
| `counter/base.py` | `BaseCounter` | `abc` | Abstract counter |
| `counter/zone.py` | `ZoneCounter` | RuntimeState, CounterConfig | Zone counting |
| `counter/line.py` | `LineCounter` | `sv.LineZone` | Line counting |
| `counter/polygon.py` | `PolygonCounter` | `sv.PolygonZone` | Polygon counting |
| `events/publisher.py` | `RedisPublisher` | `redis` | Redis publishing |
| `events/schemas.py` | `CountEvent`, `HealthEvent` | `dataclasses` | Event structures |
| `state/runtime.py` | `RuntimeState` | `redis`, `threading` | Runtime state singleton |
| `utils/logger.py` | `setup_logger()` | `logging` | Logging config |

### Interaction Diagram

```
main.py
  |-- creates: RealSenseCamera, Detector, ByteTrackWrapper, ZoneCounter, RuntimeState, RedisPublisher
  |-- loop:
  |     camera.get_frame() -> frame
  |     detector.predict(frame) -> sv.Detections
  |     tracker.update(detections) -> tracked_detections
  |     counter.update(tracked_detections) -> delta
  |     counter.annotate(frame)
  |     publisher.publish_health() [every 50 frames]
  |
  |-- RuntimeState (singleton, background thread):
  |     listens on counter.control Redis channel
  |     updates running/active_session_id
  |
  |-- ZoneCounter checks RuntimeState.running before counting

api/src/server.ts
  |-- creates: Express app, WebSocketService, RedisService
  |-- RedisService:
  |     subscribes to counter.events
  |     on "count": WebSocketService.broadcast() + SessionService.incrementCount()
  |     on "health": WebSocketService.broadcast() + EventService.insertHealth()

web/src/
  |-- WebSocketProvider connects to ws://localhost:3000
  |-- Pages consume useWebSocket() and useSessions() hooks
```

---

## 8. Configuration System

All configuration files are in `configs/` as YAML files, validated by Pydantic models in `configs/schema.py`.

### camera.yaml
```yaml
width: 1280
height: 720
fps: 30
auto_exposure: true
auto_white_balance: true
warmup_frames: 15
```

### detector.yaml
```yaml
model: "pyfarm_detection_v1.onnx"
device: "cuda:0"
task: "detect"
confidence: 0.60
iou_threshold: 0.45
img_size: 1024
max_det: 300
min_area: 100
max_aspect: 4.0
```

### tracker.yaml
```yaml
track_activation: 0.55
lost_track_buffer: 15
minimum_matching_threshold: 0.70
frame_rate: 30
```

### counter.yaml
```yaml
mode: "zone"
min_track_frames: 3
polygon:
  points: [[100, 150], [1180, 150], [1180, 570], [100, 570]]
  thickness: 2
```

---

## 9. API Reference

### Session Endpoints

**POST /session/start** — Create and start a session
- Body: `{ "name": "string", "operator": "string" }`
- Response: Session object with UUID, startTime, totalCount=0, status="running"
- Side effect: Publishes `session_started` to Redis control channel

**POST /session/stop** — Stop a session
- Body: `{ "sessionId": "uuid" }`
- Response: Updated Session with status="stopped", endTime set

**GET /session/:id** — Get session details with events and health
- Response: Session with nested events[] (last 500) and health[] (last 200)

**GET /session/** — List all sessions
- Response: Array of Sessions ordered by startTime desc

**DELETE /session/:id** — Delete a session
- Response: `{ "success": true }`

### Auth Endpoints

**POST /auth/login** — Login
- Body: `{ "email": "string", "password": "string" }`
- Response: `{ "token": "jwt-string" }`
- Validation: Admin role required

### User Endpoints (Admin Only)

**GET /users/** — List all users
**GET /users/:id** — Get user by ID
**DELETE /users/:id** — Delete user

---

## 10. WebSocket Protocol

**Endpoint:** `ws://localhost:3000`

**Connection:** Persistent, with client-side exponential backoff reconnection (1s -> 2s -> 4s -> 10s max)

**Events Sent to Clients:**

Count Event:
```json
{
  "type": "count",
  "sessionId": "uuid",
  "count": 1,
  "trackId": 45,
  "timestamp": 1751445600.123
}
```

Health Event:
```json
{
  "type": "health",
  "fps": 41.2,
  "camera": true,
  "gpuTemperature": 0.0,
  "cpuTemperature": 0.0
}
```

---

## 11. Database Schema

### Entity Relationship
```
Role (1) ---< (N) User
Session (1) ---< (N) CountEvent
Session (1) ---< (N) SystemHealth
```

### Sessions Table
| Column | Type | Default | Description |
|--------|------|---------|-------------|
| id | UUID (PK) | uuid() | Unique session identifier |
| name | VARCHAR | - | Product/session name |
| operator | VARCHAR? | null | Operator name |
| status | VARCHAR | "running" | "running" or "stopped" |
| startTime | TIMESTAMP | now() | Session start |
| endTime | TIMESTAMP? | null | Session stop |
| totalCount | INT | 0 | Accumulated fastener count |

### CountEvents Table
| Column | Type | Default | Description |
|--------|------|---------|-------------|
| id | BIGINT (PK) | autoincrement | Event ID |
| sessionId | UUID (FK) | - | Reference to Session |
| trackId | INT | - | ByteTrack object ID |
| eventType | VARCHAR | - | Always "count" |
| value | INT | 1 | Count increment |
| timestamp | TIMESTAMP | now() | Event time |
| x1, y1, x2, y2 | FLOAT? | null | Bounding box coords |

### SystemHealth Table
| Column | Type | Default | Description |
|--------|------|---------|-------------|
| id | BIGINT (PK) | autoincrement | Record ID |
| sessionId | UUID? (FK) | null | Reference to Session |
| fps | FLOAT | - | Current FPS |
| camera | BOOLEAN | - | Camera connected? |
| timestamp | TIMESTAMP | now() | Record time |

### Seed Data
| Username | Email | Password | Role |
|----------|-------|----------|------|
| admin | admin@aifarm.io | admin123 | admin |
| tech | tech@aifarm.io | tech123 | operator |
| guest | guest@aifarm.io | guest123 | viewer |

---

## 12. Literature Review Approach

The PyFarm Jetson system draws upon established literature and methodologies in the following domains:

### 12.1 Object Detection for Industrial Applications

The YOLO (You Only Look Once) family of models — particularly YOLOv8 by Ultralytics — was selected as the primary detection backbone. YOLO provides an optimal trade-off between inference speed and accuracy, critical for real-time industrial applications on resource-constrained edge devices like the NVIDIA Jetson. The system supports both standard detection and oriented bounding box (OBB) tasks via the `obb_to_aabb.py` module.

**Key References:**
- Redmon et al., "You Only Look Once: Unified, Real-Time Object Detection" (2016)
- Ultralytics YOLOv8 Documentation
- Xu et al., "RT-DETR: DETRs Beat YOLOs on Real-time Object Detection" (2024) — supported via alternative model weights

### 12.2 Multi-Object Tracking

ByteTrack (Zhang et al., 2022) is employed for its strong performance in handling occlusions and maintaining consistent object identities. The BYTE algorithm associates almost every detection box, which is beneficial for industrial settings where fasteners may partially occlude each other.

**Key References:**
- Zhang et al., "ByteTrack: Multi-Object Tracking by Associating Every Detection Box" (ECCV 2022)

### 12.3 Zone-Based Counting

The counting methodology follows a finite-state machine pattern common in industrial vision systems. Objects transition through states (`outside -> inside -> counted`) based on their spatial relationship to a defined polygon zone. The minimum frame requirement (`min_track_frames`) acts as a temporal filter.

### 12.4 Event-Driven Architecture for Real-Time Systems

The decoupling of the vision engine from the data persistence layer via Redis Pub/Sub follows established patterns in real-time stream processing. This architecture ensures inference latency is not impacted by database writes or network I/O.

**Key References:**
- Redis Pub/Sub Documentation
- Hohpe et al., "Enterprise Integration Patterns" (2004)

### 12.5 Edge Computing for Industrial IoT

Deploying ML inference on NVIDIA Jetson devices at the edge reduces latency, bandwidth usage, and cloud dependency. TensorRT optimization (planned) would further improve throughput via INT8 quantization.

---

## 13. Environment Setup

### Prerequisites

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python | >= 3.12 | Vision engine runtime |
| Node.js / Bun | >= 18 | API server runtime |
| Redis | >= 7.0 | Message broker (Pub/Sub) |
| PostgreSQL | >= 16 | Session and event database |
| Docker & Compose | >= 24 | Database containers |
| NVIDIA CUDA | >= 11.8 | GPU inference (Jetson / desktop) |
| Intel RealSense SDK | >= 2.50 | Camera driver (librealsense2) |

### Setup Steps

```bash
# 1. Clone repository
git clone <repo-url>
cd pyfarm_jetson

# 2. Start infrastructure
docker compose up -d

# 3. Setup Python environment
python3 -m venv .venv
source .venv/bin/activate
uv sync

# 4. Setup API
cd api
bun install
npx prisma generate
npx prisma db push
cd ..

# 5. Seed database (optional)
cd api && bun run src/db/seed/index.ts && cd ..

# 6. Run the system
# Terminal 1: redis-server
# Terminal 2: cd api && bun run src/server.ts
# Terminal 3: python main.py
```

### Environment Variables

**API** (`api/.env`):
```
DATABASE_URL="postgresql://postgres:postgres@localhost:5432/pyfarm?schema=public"
JWT_SECRET=<auto-generated-secret>
```

**Web** (`web/.env`):
```
VITE_API_URL=http://localhost:3000/session
VITE_API_BASE_URL=http://localhost:3000
```

---

## 14. Methodology

### 14.1 ML Pipeline Development

1. **Model Selection and Training:**
   - Dataset: Custom-labeled fastener images (bolts, nuts, screws)
   - Model: YOLOv8 trained with transfer learning from COCO pretrained weights
   - Export: ONNX format for cross-platform compatibility
   - Alternative: RT-DETR transformer-based model for higher accuracy

2. **Data Preprocessing Strategy:**
   - Configurable preprocessing (grayscale, downscaling, tiling)
   - Adaptive downscaling based on input resolution
   - Detection filtering by area and aspect ratio

3. **Tracking and Counting:**
   - ByteTrack for robust multi-object tracking
   - State machine-based zone counting with temporal filtering
   - Three counting strategies for different production line configurations

### 14.2 Software Engineering Practices

1. **Architecture:**
   - Clean separation of concerns (camera, detector, tracker, counter, events, state)
   - Abstract base classes for extensibility (BaseDetector, BaseEngine, BaseCounter)
   - Singleton pattern for runtime state management
   - Factory pattern for detector construction
   - Event-driven decoupling via Redis Pub/Sub

2. **Code Quality:**
   - Type hints throughout Python codebase
   - Pydantic validation for configuration schemas
   - Strict TypeScript configuration
   - ESLint with TypeScript and React hooks rules

3. **Configuration Management:**
   - Externalized YAML configuration files for all pipeline parameters
   - Pydantic models for runtime validation
   - CLI argument overrides for quick experimentation

4. **Error Handling:**
   - Graceful degradation on camera disconnection
   - Redis connection failure handling
   - Keyboard interrupt handling for clean shutdown

### 14.3 Empirical Validation

1. **Session-Based Metrics:**
   - Total count per session
   - Current FPS and average FPS
   - Inference time per frame
   - Detection counts (raw vs. filtered)

2. **System Health Monitoring:**
   - Camera connection status
   - Redis connection status
   - WebSocket connection status
   - Real-time FPS timeline

3. **Data Persistence:**
   - All count events stored with timestamps, track IDs, and bounding boxes
   - System health snapshots for performance analysis
   - Session metadata for production tracking

4. **Testing Capabilities:**
   - Headless mode for production deployment
   - Video file input for offline testing
   - Redis CLI simulation for API testing
   - Configurable detection confidence and zone geometry for A/B testing

---

## 15. Testing & Validation

### Current Testing

1. **Video File Playback:**
   ```bash
   python main.py --source path/to/test_video.mp4
   ```

2. **Redis Bridge Testing:**
   ```bash
   redis-cli publish counter.events '{"type":"count","sessionId":"test-123","count":1,"trackId":1,"timestamp":1751445600}'
   ```

3. **API Testing:**
   ```bash
   curl -X POST http://localhost:3000/session/start \
     -H "Content-Type: application/json" \
     -d '{"name": "Test", "operator": "QA"}'
   ```

### Validation Metrics

- **Detection Accuracy:** Configurable confidence threshold with real-time visualization
- **Tracking Robustness:** `min_track_frames` prevents transient false counts
- **System Performance:** FPS counter with exponential moving average
- **Count Accuracy:** Session total persisted to database for reconciliation

### Planned Testing Infrastructure

- Unit tests with pytest for Python modules
- Integration tests for API endpoints
- End-to-end tests with mock camera
- Performance benchmarks on Jetson devices
- CI/CD pipeline with GitHub Actions

---

## 16. Future Enhancements

1. **Multi-Camera Support:** Extend camera abstraction for multiple simultaneous streams
2. **TensorRT Optimization:** Add TensorRT engine for 2-3x inference speedup on Jetson
3. **MQTT/PLC Integration:** Industrial automation protocol support
4. **Barcode/QR Scanning:** Product identification via barcode reading
5. **Shift Management:** Operator shift tracking and reporting
6. **Export Features:** Excel/PDF report generation
7. **Cloud Sync:** Historical data synchronization
8. **Alert System:** Email/SMS notifications for production anomalies
9. **Advanced Analytics:** Production trend analysis, OEE calculation
10. **CI/CD Pipeline:** Automated testing and deployment

---

*This ARCHITECTURE.md document was generated from exhaustive exploration of the PyFarm Jetson codebase. It covers all modules, classes, functions, configuration files, data flows, and software engineering practices as of July 2026.*
