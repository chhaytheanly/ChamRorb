# 🔩 PyFarm Jetson: Fastener Counting on Conveyors

**PyFarm Jetson** is an industrial-grade, real-time fastener counting system built for NVIDIA Jetson edge devices.

By combining **YOLO object detection** with **ByteTrack multi-object tracking**, it accurately counts items like bolts, nuts, and screws on a production line. The system decoupled into a **Python Vision Engine** for heavy AI inference and a **Node.js (Express) API** for session management, linked together by low-latency Redis Pub/Sub.

---

## ✨ Features

- **Real-Time Counting**: High-accuracy detection and tracking with minimal latency.
- **Modular Architecture**: Decoupled Python vision engine and Node.js API server.
- **Session Management**: Easily start, stop, and track counting sessions by operator.
- **Web Dashboard**: Monitor live counts and system health.
- **Edge Optimized**: Designed specifically for NVIDIA Jetson platforms.

---

## 🛠️ Prerequisites

Ensure your system has the following installed before beginning:

- **Python** 3.12+
- **Node.js / Bun** 18+
- **Docker & Docker Compose**
- **Redis Server**
- **NVIDIA CUDA** (Optional, but highly recommended for GPU inference)

---

## 🚀 Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd pyfarm_jetson

```

### 2. Configure Environment Variables

You need to set up the environment files for both the API and Web services.

**API Configuration:**

```bash
cd api
cp .env.example .env

```

_Edit `api/.env` with your database credentials (e.g., `DATABASE_URL`, `JWT_SECRET`)._

**Web Configuration:**

```bash
cd ../web
cp .env.example .env

```

_Edit `web/.env` with your API endpoints (e.g., `VITE_API_URL`, `VITE_API_BASE_URL`)._

### 3. Initialize Infrastructure & App

To make setup easy, run the automated installation script. This will start your Docker containers (PostgreSQL, pgAdmin, Redis), set up the API server, and launch the web dashboard.

```bash
# Return to the root directory
cd ..

# For Linux/macOS/Windows (via Git Bash)
./install.sh

```

### 4. Setup the Database (API)

_Note: Ensure your PostgreSQL Docker container from step 3 is running before doing this._

```bash
cd api
bun install

# Generate the Prisma client and push the schema to the database
npx prisma generate
bun run migrate     # or run: npx prisma db push

# Seed the database with initial operator/system data
bun run seed

```

### 5. Setup the Web Dashboard

```bash
cd ../web
bun install

```

---

## 🧠 Running the Vision Engine

Once your infrastructure, API, and Web servers are running, you can start the Python Vision Engine to begin camera inference.

**On Linux / macOS:**

```bash
uv run tmux.py

```

**On Windows:**

```bash
uv run starter.py

```

### Advanced Command Line Options

You can customize the vision engine's behavior by passing arguments to `src.main`:

```bash
# Camera Sources
uv run python -m src.main --source realsense  # Intel RealSense (Default)
uv run python -m src.main --source 0          # Standard USB webcam
uv run python -m src.main --source video.mp4  # Local video file

# Run without UI (Perfect for headless Jetson deployments)
uv run python -m src.main --headless

# Adjust detection confidence threshold
uv run python -m src.main --conf 0.75

```

---

## 🏗️ Architecture Overview

```text
[ Admin Dashboard ]
        ↓
  [ Express API ] ←→ [ PostgreSQL Database ]
        ↓
( Redis Pub/Sub )
        ↓
[ Python Vision Engine ] ← ( Camera Feed )

```

---

## 🌐 Accessing Services

Once running, your services will be available at the following local addresses:

| Service           | URL                     | Credentials / Notes               |
| ----------------- | ----------------------- | --------------------------------- |
| **API Server**    | `http://localhost:3000` | Base endpoint for API requests    |
| **Web Dashboard** | `http://localhost:5173` | Main user interface               |
| **pgAdmin**       | `http://localhost:8080` | **Email:** pyfarm@aifarm.com <br> |

<br> **Pass:** pyfarm@2026 |

---

## 🐛 Troubleshooting

- **Database connection issues:** Ensure PostgreSQL is running via Docker (`docker ps`).
- **Camera not detected:** Check physical USB connections and ensure the RealSense SDK is properly installed on your host.
- **Redis connection failed:** Verify the Redis server container is running and accessible on its default port.
- **API not responding:** Ensure port `3000` is not being used by another application and that the API server started without errors.

## Recommendation

- **Engine:** Consider using ONNX runtime as the code is optimize for Jetson Nano.

---

## 📄 License

This project is under the license and copyright of **[AI Farm Robotics](https://aifarm.dev/)**. All rights reserved.
