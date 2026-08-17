# Project Architecture

This project is structured as a real-time vision analytics platform, designed for performance and interactive operations. It comprises three main components: a Python-based Vision Engine (`src/`), a TypeScript Backend API (`api/`), and a React-based Web Dashboard/Desktop Application (`web/`).

## High-Level Architecture Overview

```mermaid
graph TD
    subgraph "Vision Engine (Python)"
        Cam[Camera Sources] --> Work[Workers: Camera, Inference, Stream]
        Work --> Det[Detector Engine]
        Det --> Track[ByteTrack Tracker]
        Track --> Count[Counter: Line, Zone, Polygon]
        Count --> Pub[Event Publisher]
    end

    subgraph "Backend API (TypeScript/Bun)"
        Pub -- WebSocket / HTTP --> API[API Server]
        API --> DB[(Database: Prisma)]
    end

    subgraph "Interactive UI (React/Vite)"
        API -- REST & WebSocket --> Web[Web Dashboard / App]
        Web --> User([User])
    end

    subgraph "Desktop Application (PyQT6)"
        API -- REST & WebSocket --> Desktop[Interactive UI]
        Desktop --> User([User])
    end
```

## 1. Vision Engine (`src/`)

The Python vision engine is built for high-performance edge computing (e.g., Jetson devices). It uses a modular, worker-based architecture to process video streams, detect and track objects, and emit analytical events.

*   **Cameras (`src/camera/`)**: Provides abstractions for different video input sources, including standard webcams/RTSP (`opencv.py`), depth cameras (`realsense.py`), and mock streams (`mock.py`).
*   **Workers (`src/workers/`)**: Implements multi-threading or multi-processing to ensure the camera capture, ML inference, and stream outputs do not block each other, maximizing FPS.
*   **Detector (`src/detector/`)**: Contains the inference engine logic. It supports pre-processing and handles the heavy lifting of running deep learning models for object detection.
*   **Trackers (`src/trackers/`)**: Implements object tracking, primarily using `ByteTrack`, to assign persistent IDs to detected objects across frames.
*   **Counter (`src/counter/`)**: Evaluates spatial logic to generate analytics. It supports line crossing, zone presence, and polygon regions.
*   **Events (`src/events/`)**: Formats and publishes real-time analytics and system state changes using a publisher architecture, allowing decoupled communication with the API.
*   **State & Configs**: Runtime configurations are managed via YAML (`src/configs/`), and internal state transitions are governed by `src/state/runtime.py`.

## 2. Backend API (`api/`)

The backend is a fast, modern API built using TypeScript and Bun, acting as the bridge between the Vision Engine's raw data and the end-user interfaces.

*   **Runtime**: Powered by Bun for high-performance I/O and fast execution.
*   **Database (`api/prisma/`)**: Uses Prisma ORM for type-safe database interactions, managing schemas for sessions, events, user auth, etc.
*   **Modules (`api/src/modules/`)**: Organized into domain-specific modules handling business logic (e.g., querying historical events, managing configurations).
*   **Real-time Communication**: Facilitates WebSocket connections to stream real-time bounding boxes, system health, and live statistics to the frontend.

## 3. Web & Desktop Application (`web/`)

The frontend is a responsive React application bootstrapped with Vite, designed for both browser viewing and packaged desktop interactive operations.

*   **Pages (`web/src/pages/`)**: Includes specific views for operations:
    *   `LiveMonitorPage`: Real-time streaming and interaction with the Vision Engine.
    *   `DashboardPage`: High-level metrics and data visualization.
    *   `EventsPage` & `SessionsPage`: Historical data analysis.
    *   `HealthPage`: System and edge device status.
*   **Real-time Providers (`web/src/providers/WebSocketProvider.tsx`)**: Manages stable WebSocket connections to receive live video frames, tracking metadata, and counter events directly from the API/Engine.
*   **Services (`web/src/services/`)**: REST API clients for authentication, fetching historical data, exporting CSVs (`csv.ts`), and generating reports (`pdf.ts`).
*   **Internationalization (`web/src/i18n/`)**: Supports multiple languages, including English and Khmer.

## Workflow

1. The **Vision Engine** captures frames from configured edge cameras (RealSense/CCTV).
2. Frames are passed to the **Detector** and **Tracker** to identify objects.
3. The **Counter** module evaluates these tracked objects against user-defined spatial rules (e.g., crossing a line).
4. Results and metrics are emitted via the **Event Publisher**.
5. The **API** receives these events, storing permanent data in the Database (via Prisma) and broadcasting live updates.
6. The **Web App** connects via WebSockets for real-time visualization (`LiveMonitorPage`) and queries the API via REST for historical analysis and configuration.
