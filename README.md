# PyFarm Jetson - Session-Based Fastener Counting System

An industrial-grade, real-time fastener counting system built for NVIDIA Jetson devices. Uses YOLO object detection, ByteTrack multi-object tracking, and polygon zone counting to accurately count fasteners (bolts, nuts, screws) on a production line.

The system is split into two decoupled components:
- **Python Vision Engine** - Camera acquisition, AI inference, tracking, and counting
- **Node.js (Express) API** - Session management, database persistence, WebSocket streaming

They communicate through **Redis Pub/Sub**, ensuring the vision engine runs at maximum FPS without being blocked by database or network operations.

---

## Architecture

```
+----------------------+
|   Admin Dashboard    |
|   (React / Next.js)  |
+----------+-----------+
           |
           | REST + WebSocket
           |
+----------v-----------+
|    Express.js API    |
|----------------------|
| Session Management   |
| PostgreSQL (Prisma)  |
| Redis Subscriber     |
| WebSocket Gateway    |
+----------+-----------+
           |
      Redis Pub/Sub
           |
+----------v-----------+
| Python Vision Engine |
|----------------------|
| RealSense Camera     |
| YOLO Detection       |
| ByteTrack Tracker    |
| Polygon Zone Counter |
| Redis Publisher      |
+----------------------+
```

---

## Project Structure

```
pyfarm_jetson/
|
|-- main.py                     # Python entry point (camera loop)
|
|-- camera/
|   |-- realsense.py            # Intel RealSense D400 camera driver
|
|-- configs/
|   |-- camera.yaml             # Camera resolution, FPS settings
|   |-- counter.yaml            # Counting zone polygon, mode selection
|   |-- detector.yaml           # YOLO model path, confidence, device
|   |-- tracker.yaml            # ByteTrack tracking parameters
|   |-- logging.yaml            # Python logging configuration
|   |-- schema.py               # Pydantic config validation schemas
|
|-- counter/
|   |-- base.py                 # Abstract base counter class
|   |-- zone.py                 # Polygon zone counter (primary)
|   |-- line.py                 # Line crossing counter (alternative)
|   |-- polygon.py              # Supervision polygon counter (alternative)
|
|-- detector/
|   |-- factory.py              # Detector builder (loads from config)
|   |-- detector.py             # Main detector wrapper
|   |-- base.py                 # Abstract base detector
|   |-- engine/
|   |   |-- ultralytics.py      # Ultralytics YOLO engine
|   |   |-- base.py             # Abstract engine base
|   |-- preprocess/
|       |-- preprocess.py       # Image preprocessing pipeline
|       |-- postprocess.py      # Detection postprocessing
|       |-- obb_to_aabb.py      # Oriented BB to axis-aligned BB converter
|
|-- trackers/
|   |-- byte_track.py           # ByteTrack wrapper using Supervision
|
|-- events/                     # Redis event publishing (Phase 2)
|   |-- publisher.py            # RedisPublisher class
|   |-- schemas.py              # CountEvent, HealthEvent dataclasses
|
|-- state/                      # Runtime state management (Phase 2)
|   |-- runtime.py              # RuntimeState singleton + Redis subscriber
|
|-- utils/
|   |-- logger.py               # Structured logging setup
|   |-- fps.py                  # FPS calculation utilities
|   |-- color.py                # Color constants
|
|-- models/                     # YOLO/ONNX model weights
|   |-- pyfarm_detection_v1.onnx
|   |-- rt_detr_v0.onnx
|
|-- api/                        # Express.js REST API (Phase 3)
|   |-- src/
|   |   |-- server.ts           # Entry point (Express + WebSocket + Redis)
|   |   |-- app.ts              # Express app configuration and routes
|   |   |-- db/
|   |   |   |-- prisma.ts       # Prisma client singleton
|   |   |-- modules/
|   |       |-- websocket.ts    # WebSocket gateway (broadcasts to frontend)
|   |       |-- routes/
|   |       |   |-- session.routes.ts   # REST endpoints for sessions
|   |       |-- services/
|   |           |-- session.service.ts  # Session CRUD operations
|   |           |-- event.service.ts    # Count event + health persistence
|   |           |-- redis.service.ts    # Redis pub/sub bridge
|   |-- prisma/
|   |   |-- schema.prisma       # Database schema (Session, CountEvent, SystemHealth)
|   |-- .env                    # DATABASE_URL and environment config
|   |-- package.json
|   |-- tsconfig.json
|
|-- docker/
|   |-- Dockerfile.dev
|   |-- Dockerfile.prod
|-- docker-compose.yml          # PostgreSQL + pgAdmin containers
|-- nginx/
|   |-- nginx.d.conf            # Reverse proxy config (production)
|
|-- docs/
|   |-- SETUP.md                # Full implementation specification
```

---

## Prerequisites

| Dependency       | Version   | Purpose                          |
|------------------|-----------|----------------------------------|
| Python           | >= 3.12   | Vision engine runtime            |
| Node.js / Bun    | >= 18     | API server runtime               |
| Redis            | >= 7.0    | Message broker (Pub/Sub)         |
| PostgreSQL       | >= 16     | Session and event database       |
| Docker & Compose | >= 24     | Database containers              |
| NVIDIA CUDA      | >= 11.8   | GPU inference (Jetson / desktop) |
| Intel RealSense SDK | >= 2.50 | Camera driver (librealsense)   |

---

## Setup Guide

### 1. Clone the Repository

```bash
git clone <repository-url>
cd pyfarm_jetson
```

### 2. Start the Database (PostgreSQL + pgAdmin)

The project uses Docker Compose to run PostgreSQL and pgAdmin.

```bash
docker compose up -d
```

This starts:
- **PostgreSQL** on `localhost:5432` (user: `postgres`, password: `postgres`, db: `pyfarm`)
- **pgAdmin** on `localhost:8080` (email: `pyfarm@aifarm.com`, password: `pyfarm@2026`)

### 3. Install and Start Redis

Redis is the message broker between the Python engine and the API.

```bash
# Ubuntu / Debian / Jetson
sudo apt-get update
sudo apt-get install redis-server -y
sudo systemctl start redis-server
sudo systemctl enable redis-server

# Verify
redis-cli ping
# Expected output: PONG
```

### 4. Setup the Python Vision Engine

```bash
# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies using uv (recommended) or pip
uv sync
# OR
pip install -e .
```

#### Python Dependencies (from `pyproject.toml`)

| Package         | Purpose                              |
|-----------------|--------------------------------------|
| ultralytics     | YOLO model loading and inference     |
| supervision     | ByteTrack tracking, annotations      |
| opencv-python   | Image processing and GUI display     |
| pyrealsense2    | Intel RealSense camera SDK           |
| numpy           | Array operations                     |
| pyyaml          | YAML config file parsing             |
| pydantic        | Config schema validation             |
| redis           | Redis Pub/Sub client                 |

### 5. Setup the Express API

```bash
cd api

# Install dependencies using Bun (recommended) or npm
bun install
# OR
npm install

# Generate the Prisma client
npx prisma generate

# Push the database schema to PostgreSQL
npx prisma db push
```

#### API Environment Variables

Edit `api/.env` to match your PostgreSQL connection:

```env
DATABASE_URL="postgresql://postgres:postgres@localhost:5432/pyfarm?schema=public"
```

If your PostgreSQL is running inside Docker (default), the above URL is already correct.

---

## Running the System

You need **three terminals** (or use a process manager like `pm2`).

### Terminal 1: Redis (if not running as a service)

```bash
redis-server
```

### Terminal 2: Start the API Server

```bash
cd api
bun run src/server.ts
```

Expected output:
```
WebSocket Server initialized
Server is running on http://localhost:3000
Connected to Redis Pub/Sub
```

### Terminal 3: Start the Python Vision Engine

```bash
source .venv/bin/activate
python main.py
```

#### Python CLI Arguments

| Flag         | Default      | Description                                      |
|--------------|--------------|--------------------------------------------------|
| `--headless` | `false`      | Run without OpenCV GUI window                    |
| `--conf`     | `0.60`       | Override detection confidence threshold          |
| `--zone`     | from config  | Override counting zone polygon (comma-separated) |
| `--source`   | `realsense`  | Camera source: `realsense`, webcam index, or video file path |

Examples:
```bash
# Run with RealSense camera (default)
python main.py

# Run headless on Jetson (no monitor)
python main.py --headless

# Run with a video file for testing
python main.py --source path/to/video.mp4

# Run with webcam index 0
python main.py --source 0

# Override confidence threshold
python main.py --conf 0.75
```

---

## API Endpoints

### Session Management

| Method | Endpoint               | Description                    |
|--------|------------------------|--------------------------------|
| POST   | `/session/start`       | Create and start a new session |
| POST   | `/session/stop`        | Stop the active session        |
| GET    | `/session/:id`         | Get session details by ID      |

### Start a Session

```bash
curl -X POST http://localhost:3000/session/start \
  -H "Content-Type: application/json" \
  -d '{"name": "Bolt", "operator": "John"}'
```

Response:
```json
{
  "id": "a1b2c3d4-...",
  "name": "Bolt",
  "operator": "John",
  "status": "running",
  "totalCount": 0,
  "startTime": "2026-07-02T06:00:00.000Z"
}
```

### Stop a Session

```bash
curl -X POST http://localhost:3000/session/stop \
  -H "Content-Type: application/json" \
  -d '{"sessionId": "a1b2c3d4-..."}'
```

### Get Session Details

```bash
curl http://localhost:3000/session/a1b2c3d4-...
```

---

## Redis Communication

All communication between Python and the API flows through the `counter.events` Redis channel.

### Events Published by Python

**Count Event** (when a fastener exits the counting zone):
```json
{
  "type": "count",
  "sessionId": "a1b2c3d4-...",
  "count": 1,
  "trackId": 45,
  "timestamp": 1751445600.123
}
```

**Health Event** (every ~50 frames):
```json
{
  "type": "health",
  "fps": 41.2,
  "camera": true,
  "gpuTemperature": 0.0,
  "cpuTemperature": 0.0
}
```

### Events Published by API

**Session Started** (triggers Python to begin counting):
```json
{
  "type": "session_started",
  "sessionId": "a1b2c3d4-...",
  "name": "Bolt"
}
```

**Session Stopped** (triggers Python to pause counting):
```json
{
  "type": "session_stopped",
  "sessionId": "a1b2c3d4-..."
}
```

---

## WebSocket

The API exposes a WebSocket server on the same port as the HTTP server (`ws://localhost:3000`).

All Redis events (counts, health) are automatically broadcast to all connected WebSocket clients. Connect from your frontend:

```javascript
const ws = new WebSocket("ws://localhost:3000");

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  
  if (data.type === "count") {
    console.log("New count:", data.count);
  } else if (data.type === "health") {
    console.log("FPS:", data.fps);
  }
};
```

---

## Database Schema

### Sessions Table

| Column      | Type      | Description                       |
|-------------|-----------|-----------------------------------|
| id          | UUID      | Primary key                       |
| name        | VARCHAR   | Product name (e.g., "Bolt")       |
| operator    | VARCHAR   | Operator name (optional)          |
| status      | VARCHAR   | "running" or "stopped"            |
| totalCount  | INT       | Accumulated fastener count        |
| startTime   | TIMESTAMP | When the session started          |
| endTime     | TIMESTAMP | When the session was stopped      |

### CountEvent Table

| Column    | Type      | Description                          |
|-----------|-----------|--------------------------------------|
| id        | BIGINT    | Auto-incrementing primary key        |
| sessionId | UUID      | Foreign key to Sessions              |
| trackId   | INT       | ByteTrack object tracking ID         |
| eventType | VARCHAR   | Always "count"                       |
| value     | INT       | Count increment (default: 1)         |
| timestamp | TIMESTAMP | When the event occurred              |
| x1-y2     | FLOAT     | Bounding box coordinates (optional)  |

### SystemHealth Table

| Column    | Type      | Description                          |
|-----------|-----------|--------------------------------------|
| id        | BIGINT    | Auto-incrementing primary key        |
| sessionId | UUID      | Foreign key to Sessions (nullable)   |
| fps       | FLOAT     | Current frames per second            |
| camera    | BOOLEAN   | Whether the camera is connected      |
| timestamp | TIMESTAMP | When the health check was recorded   |

---

## Configuration Files

All Python configuration is stored in `configs/` as YAML files.

### `configs/detector.yaml`

```yaml
model: "pyfarm_detection_v1.onnx"   # Model file in models/ directory
device: "cuda:0"                     # cuda:0 for GPU, cpu for CPU
confidence: 0.60                     # Detection confidence threshold
iou_threshold: 0.45                  # Non-max suppression IoU threshold
img_size: 1024                       # Input image size
```

### `configs/counter.yaml`

```yaml
mode: "zone"              # "zone", "line", or "polygon"
min_track_frames: 3       # Minimum frames inside zone to count

polygon:
  points: [[100, 150], [1180, 150], [1180, 570], [100, 570]]
  thickness: 2
```

### `configs/tracker.yaml`

Contains ByteTrack parameters (track buffer, match threshold, etc.).

---

## How the Counting Logic Works

1. The camera captures a frame.
2. YOLO runs inference and detects fastener bounding boxes.
3. ByteTrack assigns a persistent tracking ID to each detection.
4. The `ZoneCounter` checks if each object's center point is inside the counting polygon.
5. Each tracked object has a state: `outside` -> `inside` -> `counted`.
6. When an object transitions from `inside` to `outside` and has been inside for at least `min_track_frames` frames, the count increments.
7. If a session is active (`RuntimeState.running == True`), the count event is published to Redis.
8. The API receives the event, saves it to PostgreSQL, and broadcasts it via WebSocket.

---

## Testing Without a Camera

You can test the full pipeline without hardware.

### Test the API (cURL)

```bash
# Start a session
curl -X POST http://localhost:3000/session/start \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Bolt", "operator": "QA"}'

# Verify it was created
curl http://localhost:3000/session/<session-id>
```

### Test the Redis Bridge (redis-cli)

Simulate what the Python engine would send:

```bash
# Simulate a session start event
redis-cli publish counter.events '{"type":"session_started","sessionId":"test-123","name":"Bolt"}'

# Simulate a count event
redis-cli publish counter.events '{"type":"count","sessionId":"<real-session-id>","count":1,"trackId":1,"timestamp":1751445600}'

# Simulate a health event
redis-cli publish counter.events '{"type":"health","fps":41.2,"camera":true}'
```

### Test with a Video File

```bash
python main.py --source path/to/test_video.mp4
```

---

## Deployment on Jetson

For headless production deployment on a Jetson device:

```bash
# Start all infrastructure
docker compose up -d           # PostgreSQL + pgAdmin
sudo systemctl start redis     # Redis

# Start the API (background)
cd api && bun run src/server.ts &

# Start the vision engine (headless)
cd .. && python main.py --headless
```

Consider using `systemd` services or `pm2` to manage the API and Python processes in production.

---

## pgAdmin Access

After running `docker compose up -d`, access pgAdmin at:

- **URL:** http://localhost:8080
- **Email:** `pyfarm@aifarm.com`
- **Password:** `pyfarm@2026`

To connect to the database in pgAdmin:
1. Add New Server
2. Name: `PyFarm`
3. Host: `postgres` (if accessing from within Docker) or `localhost` (if accessing from host)
4. Port: `5432`
5. Username: `postgres`
6. Password: `postgres`
7. Database: `pyfarm`

---

## Troubleshooting

### Redis Connection Refused (`ECONNREFUSED 127.0.0.1:6379`)

Redis is not running. Start it:
```bash
sudo systemctl start redis-server
```

### Prisma: Cannot find module `@prisma/client`

Regenerate the Prisma client:
```bash
cd api && npx prisma generate
```

### Database tables don't exist

Push the schema to your database:
```bash
cd api && npx prisma db push
```

### Python: `No module named 'redis'`

Install the Python Redis client:
```bash
pip install redis
```

### Camera not found

Ensure the Intel RealSense SDK (`librealsense2`) is installed and the camera is connected via USB 3.0.

---

## Future Enhancements

The architecture is designed to support future features without significant refactoring:

- User authentication and RBAC
- Multiple production lines
- PLC / MQTT integration
- Shift management
- Export to Excel / PDF
- Barcode or QR code scanning
- Multi-camera support
- Cloud synchronization
- Production analytics dashboard
- Alert notifications

---

## License

Internal use only. Contact the development team for licensing information.
