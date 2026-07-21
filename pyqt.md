You are an expert Python, PyQt6, and Systems Integration Developer. 

## CONTEXT
I am building a "Jetson Fastener Counter" application. 
- The backend is a Python vision engine (using OpenCV, Supervision, YOLO, ByteTrack).
- The frontend/API is an Express JS application.
- They currently communicate via Redis Pub/Sub. The Python engine listens to `counter.control` for commands (like `session_started`, `session_stopped`) and publishes events to `counter.events`.
- Currently, the Python engine runs via a CLI (`main.py`) with a basic OpenCV `cv2.imshow` GUI or a headless threaded mode. 

## OBJECTIVE
I need to build a **new, native PyQt6 desktop application** to replace the basic OpenCV GUI. This desktop app will be used by local operators for real-time video monitoring, starting/stopping sessions, and viewing live stats. 

Crucially, this PyQt6 app must integrate seamlessly with the existing architecture: it must use the existing vision logic and publish the exact same Redis payloads so the Express JS API continues to work without modification.

## INSTRUCTIONS

Please execute this task in the following strict phases. Do not skip phases.

### Phase 1: Codebase Analysis (Read-Only)
Before writing any code, read and analyze the following files to understand the current architecture:
1. `state/runtime.py`: Understand the `RuntimeState` singleton, how it handles Redis Pub/Sub, and its thread locks.
2. `main.py`: Understand the current inference loop, camera initialization, and how the CLI arguments work.
3. `workers/` (camera_worker.py, inference_worker.py, stream_worker.py): Understand the current threading model.
4. `events/publisher.py`: Understand the exact JSON payload structure sent to Redis.
5. `configs/`: Briefly check how configurations are loaded.

*Output a brief summary of your findings, specifically noting the Redis channel names, the exact JSON payload structures for `session_started`/`session_stopped`, and how the camera/detector are initialized.*

### Phase 2: Module Setup & Architecture
Create a completely new, isolated module for the desktop app so we don't break the existing CLI/headless modes.
1. Create a new directory: `desktop_app/`
2. Inside it, create:
   - `__init__.py`
   - `main.py` (The entry point for the PyQt6 app)
   - `ui/main_window.py` (The QMainWindow UI)
   - `workers/vision_thread.py` (The QThread for the vision pipeline)
3. Update `requirements.txt` or `pyproject.toml` to include `PyQt6`.

### Phase 3: Implementation
Implement the PyQt6 application with the following requirements:

**1. The Vision Thread (`desktop_app/workers/vision_thread.py`)**
- Inherit from `QThread`.
- Initialize the Camera, Detector, Tracker, and Counter using the existing factory functions from the codebase.
- Run the inference loop. 
- Use `pyqtSignal` to emit:
  - `frame_ready(QImage)` for the video feed.
  - `stats_ready(dict)` for live stats (count, fps, tracks).
- **CRITICAL:** When the user clicks "Start" or "Stop" in the UI, this thread must publish the EXACT same JSON payloads to the `counter.control` Redis channel that the old `main.py` did. Use the existing `RedisPublisher` or `RuntimeState` logic.

**2. The Main Window (`desktop_app/ui/main_window.py`)**
- Create a clean, professional UI.
- **Video Feed:** Use a `QLabel` to display the video. Convert the OpenCV BGR frame to RGB, then to a `QImage`, and scale it to fit the label while maintaining aspect ratio. Do NOT use MJPEG or HTTP streaming; render it natively.
- **Controls:** Add prominent "Start Session" and "Stop Session" buttons. 
- **Stats Panel:** Display real-time metrics (Total Count, FPS, Inference Time, Tracks) updated via the `stats_ready` signal.
- **Status Bar:** Show connection status to the camera and Redis.

**3. The Entry Point (`desktop_app/main.py`)**
- Parse basic arguments (like `--source` for the camera).
- Initialize the `QApplication`.
- Instantiate and show the `MainWindow`.
- Ensure graceful shutdown (stopping the camera, quitting the QThread, closing Redis connections) when the window is closed.

### Phase 4: Integration & Refactoring
1. Ensure the new PyQt6 app can successfully import and use the existing `configs/`, `detector/`, `trackers/`, and `counter/` modules without circular dependencies.
2. If the existing `RuntimeState` singleton causes issues with PyQt6's event loop, adapt it or create a PyQt-specific wrapper, but ensure the Redis Pub/Sub remains intact.
3. Add comments explaining how the PyQt6 app replaces the old `cv2.imshow` flow.

## CONSTRAINTS
- DO NOT delete or modify the existing `main.py` CLI logic yet. The new app must live alongside it.
- DO NOT change the Redis channel names or JSON payload structures. The Express JS API relies on them.
- Use native PyQt6 rendering for the video. Do not use `cv2.imshow` inside the PyQt app.
- Ensure the UI does not freeze. All heavy vision processing MUST happen in the `QThread`.

Acknowledge these instructions, perform Phase 1, and wait for my confirmation before proceeding to Phase 2.