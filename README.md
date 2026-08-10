# An Accurate Fasteners Counting on the Conveyors

**PyFarm Jetson** is an industrial-grade, real-time fastener counting system built for NVIDIA Jetson devices. It utilizes YOLO object detection and ByteTrack multi-object tracking to accurately count items (e.g., bolts, nuts, screws) on a production line. The project features a Python Vision Engine for AI inference and a Node.js (Express) API for session management, communicating efficiently via Redis Pub/Sub.

## Features
- **Real-time counting**: High-accuracy detection and tracking with minimal latency
- **Modular architecture**: Decoupled vision engine and API server
- **Session management**: Start/stop counting sessions with operator tracking
- **Web dashboard**: Monitor counts and system health in real-time
- **Jetson optimized**: Designed for edge deployment on NVIDIA Jetson platforms

## Prerequisites
- Python 3.12+
- Node.js/Bun 18+
- Docker & Docker Compose
- Redis server
- NVIDIA CUDA (for GPU inference) (if have)

## Setup Instructions

### 1. Clone the repository
```bash
git clone <repository-url>
cd pyfarm_jetson
```

### 2. Configure environment variables
```bash
# API configuration
cp api/.env.example api/.env
# Edit api/.env with your database credentials:
# DATABASE_URL="postgresql://postgres:postgres@localhost:5432/pyfarm?schema=public"
# JWT_SECRET="your-secret-key"

# Web configuration
cp web/.env.example web/.env
# Edit web/.env with your API endpoints:
# VITE_API_URL=http://localhost:3000/session
# VITE_API_BASE_URL=http://localhost:3000
```

### 3. Setup the API
Before running the automated setup, you need to prepare the API:

```bash
cd api

# Install dependencies
bun install

# Generate Prisma client
npx prisma generate

# Or you can use bun (Recommended)
bun run migrate

# Push database schema to PostgreSQL
npx prisma db push

# Seed the database with initial data
bun run src/db/seed/index.ts

# Or you can run
bun run seed

cd ..
```

### 4. Set up Web

```bash
cd web/
bun install
```

### 5. Run automated setup
```bash
# For Linux/macOS
./install.sh

# For Windows (use Git Bash)
./install.sh
```

This script will:
- Start PostgreSQL and pgAdmin via Docker
- Initialize Redis
- Set up the API server on port 3000
- Launch the web dashboard on port 5173
- Start the desktop application

## Running the System

### Start the Vision Engine
After the automated setup completes:

**Linux/macOS:**
```bash
uv run tmux.py
```

**Windows:**
```bash
uv run starter.py
```

### Command Line Options
```bash
# Run with different camera sources
uv run python -m src.main --source realsense  # Intel RealSense (default)
uv run python -m src.main --source 0          # USB webcam
uv run python -m src.main --source video.mp4  # Video file

# Run in headless mode (for Jetson without display)
uv run python -m src.main --headless

# Adjust detection confidence
uv run python -m src.main --conf 0.75
```

## Architecture Overview
```
Admin Dashboard → Express API → Redis Pub/Sub → Python Vision Engine
                      ↓
               PostgreSQL Database
```

## Accessing Services
- **API Server**: http://localhost:3000
- **Web Dashboard**: http://localhost:5173
- **pgAdmin**: http://localhost:8080 (email: pyfarm@aifarm.com, password: pyfarm@2026)

## Troubleshooting
1. **Database connection issues**: Ensure PostgreSQL is running via Docker
2. **Camera not detected**: Check USB connections and RealSense SDK installation
3. **Redis connection failed**: Verify Redis server is running and accessible
4. **API not responding**: Check if port 3000 is available and API server started correctly

## License

This project is under the license and the copyright of [AI Farm Robotics](https://aifarm.dev/) Company.