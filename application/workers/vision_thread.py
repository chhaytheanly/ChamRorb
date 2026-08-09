import json
import time
import urllib.request
from typing import Union

import cv2
import supervision as sv
import yaml

from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtGui import QImage

from src.camera.factory import create_camera
from src.configs.schema import CounterConfig, DetectorConfig, TrackerConfig
from src.counter.line import LineCounter
from src.counter.polygon import PolygonCounter
from src.counter.zone import ZoneCounter
from src.detector.factory import build_detector
from src.events.publisher import RedisPublisher
from src.state.runtime import RuntimeState
from src.trackers.byte_track import ByteTrackWrapper


class VisionThread(QThread):
    frame_ready = pyqtSignal(QImage)
    stats_ready = pyqtSignal(dict)
    session_error = pyqtSignal(str)
    session_completed = pyqtSignal(str, str)

    def __init__(self, source: str = "realsense", api_url: str = "http://localhost:3000", parent=None):
        super().__init__(parent)
        self.source = source
        self.api_url = api_url.rstrip("/")
        self._running = True
        self._pending_start_name = None
        self._pending_start_operator = "local"
        self._pending_stop = False
        self._config_reload_requested = False

    def _load_config(self, path: str, schema_class):
        with open(path) as f:
            raw = yaml.safe_load(f)
        return schema_class(**raw)

    def _build_pipeline(self, publisher):
        det_cfg = self._load_config("src/configs/detector.yaml", DetectorConfig)
        trk_cfg = self._load_config("src/configs/tracker.yaml", TrackerConfig)
        cnt_cfg = self._load_config("src/configs/counter.yaml", CounterConfig)

        detector = build_detector("src/configs/detector.yaml")
        tracker = ByteTrackWrapper("src/configs/tracker.yaml")

        if cnt_cfg.mode == "line":
            counter = LineCounter("src/configs/counter.yaml")
        elif cnt_cfg.mode == "polygon":
            counter = PolygonCounter("src/configs/counter.yaml")
        elif cnt_cfg.mode == "zone":
            counter = ZoneCounter("src/configs/counter.yaml")
        else:
            raise ValueError(f"Unsupported counter mode: {cnt_cfg.mode}")

        counter.names = detector.names

        if not hasattr(counter, "publisher"):
            counter.publisher = publisher

        return detector, tracker, counter, cnt_cfg, det_cfg

    def run(self):
        runtime = RuntimeState()
        publisher = RedisPublisher()

        parsed_source: Union[int, str] = (
            int(self.source) if self.source.isdigit() else self.source
        )

        try:
            camera = create_camera(parsed_source)
            camera.start()
        except Exception as e:
            self.stats_ready.emit({"error": f"Camera init failed: {e}"})
            return

        try:
            detector, tracker, counter, cnt_cfg, det_cfg = self._build_pipeline(publisher)
            self._counter = counter
        except Exception as e:
            self.stats_ready.emit({"error": f"Pipeline init failed: {e}"})
            camera.stop()
            return

        runtime.set_pipeline(detector=detector, tracker=tracker, counter=counter)

        frame_count = 0
        last_inference_ms = 0.0
        raw_det_count = 0
        filtered_det_count = 0
        last_tracks = sv.Detections.empty()
        last_tick = time.perf_counter()
        last_frame_emit = 0.0
        last_stats_emit = 0.0
        fps = 0.0
        total_detections = 0
        uptime_start = time.time()

        while self._running:
            if self._config_reload_requested:
                try:
                    detector, tracker, counter, cnt_cfg, det_cfg = self._build_pipeline(publisher)
                    self._counter = counter
                    runtime.set_pipeline(detector=detector, tracker=tracker, counter=counter)
                except Exception:
                    pass
                self._config_reload_requested = False

            if self._pending_start_name:
                self._do_start_session(self._pending_start_name, self._pending_start_operator)
                self._pending_start_name = None

            if self._pending_stop:
                self._do_stop_session()
                self._pending_stop = False

            frame = camera.get_frame()
            if frame is None:
                time.sleep(0.001)
                continue

            frame_count += 1
            now = time.perf_counter()
            dt = now - last_tick
            last_tick = now
            if dt > 0:
                current_fps = 1.0 / dt
                fps = current_fps if fps == 0.0 else (fps * 0.9 + current_fps * 0.1)

            runtime.fps = fps
            runtime.camera_connected = True

            if frame_count % 50 == 0:
                publisher.publish_health(
                    fps=fps,
                    camera_connected=True,
                    session_id=runtime.active_session_id,
                )

            run_inference = frame_count % max(1, detector.infer_every) == 0
            if run_inference:
                raw_detections, last_inference_ms = detector.predict(frame)
                raw_det_count = len(raw_detections)
                tracks = tracker.update(raw_detections)
                filtered_det_count = len(tracks)
                last_tracks = tracks
                total_detections += filtered_det_count
            else:
                tracks = last_tracks

            if cnt_cfg.mode == "zone":
                counter.update(tracks)
                counter.annotate(frame, tracks)
            else:
                counter.update(tracks)
                counter.annotate(frame)

            total = getattr(counter, "total_count", 0)
            runtime.current_count = total

            ui_now = time.perf_counter()
            if ui_now - last_frame_emit >= 1 / 30:
                rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_image.shape
                bytes_per_line = ch * w
                qimage = QImage(
                    rgb_image.data, w, h, bytes_per_line, QImage.Format.Format_RGB888
                ).copy()
                self.frame_ready.emit(qimage)
                last_frame_emit = ui_now

            if ui_now - last_stats_emit >= 0.1:
                uptime_seconds = int(time.time() - uptime_start)
                self.stats_ready.emit(
                    {
                        "count": total,
                        "fps": round(fps, 1),
                        "inference_ms": round(last_inference_ms, 1),
                        "tracks": len(tracks) if tracks is not None else 0,
                        "raw_detections": raw_det_count,
                        "filtered_detections": filtered_det_count,
                        "total_detections": total_detections,
                        "running": runtime.running,
                        "session_name": runtime.session_name or "",
                        "session_id": runtime.active_session_id or "",
                        "camera_connected": runtime.camera_connected,
                        "redis_connected": publisher.redis_client is not None,
                        "frame_count": frame_count,
                        "uptime": uptime_seconds,
                        "model": det_cfg.model,
                        "engine": det_cfg.engine,
                        "device": det_cfg.device,
                        "confidence": det_cfg.confidence,
                        "img_size": det_cfg.img_size,
                        "counter_mode": cnt_cfg.mode,
                    }
                )
                last_stats_emit = ui_now

        camera.stop()

    def request_start_session(self, name: str = "PyQt Session", operator: str = "local"):
        self._pending_start_name = name
        self._pending_start_operator = operator

    def request_stop_session(self):
        self._pending_stop = True

    def request_config_reload(self):
        self._config_reload_requested = True

    def _do_start_session(self, name: str, operator: str = "local"):
        try:
            payload = json.dumps({"name": name, "operator": operator}).encode()
            req = urllib.request.Request(
                f"{self.api_url}/session/start",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                result = json.loads(resp.read().decode())
                session_id = result.get("id", "")

                runtime = RuntimeState()
                with runtime.lock:
                    runtime.active_session_id = session_id
                    runtime.session_name = name
                    runtime.running = True
                    runtime.current_count = 0
                
                self.session_completed.emit("started", name)
        except Exception as e:
            self.session_error.emit(f"Session start failed: {e}")

    def _do_stop_session(self):
        session_id = RuntimeState().active_session_id
        if not session_id:
            self.session_error.emit("No active session to stop")
            return
        try:
            payload = json.dumps({"sessionId": session_id}).encode()
            req = urllib.request.Request(
                f"{self.api_url}/session/stop",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5):
                pass

            runtime = RuntimeState()
            with runtime.lock:
                runtime.running = False
                runtime.active_session_id = None
                runtime.session_name = None
                runtime.current_count = 0
            
            self._counter.reset()
            self.session_completed.emit("stopped", "")
        except Exception as e:
            self.session_error.emit(f"Session stop failed: {e}")

    def stop(self):
        self._running = False
        self.wait(3000)
