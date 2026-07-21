import json
import urllib.request

from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtGui import QImage

from application.workers.api_thread import ApiPollThread
from application.workers.redis_thread import RedisSubscriberThread
from application.workers.session_thread import SessionListThread
from application.workers.vision_thread import VisionThread
from application.workers.websocket_thread import WebSocketThread


class ApplicationController(QObject):
    frame_changed = pyqtSignal(QImage)
    stats_changed = pyqtSignal(dict)
    api_status_changed = pyqtSignal(dict)
    session_failed = pyqtSignal(str)
    session_completed = pyqtSignal(str, str)
    realtime_event = pyqtSignal(dict)
    engine_config_changed = pyqtSignal(dict)
    ws_connected = pyqtSignal(bool)
    redis_connected = pyqtSignal(bool)

    def __init__(self, source: str, api_url: str, parent=None):
        super().__init__(parent)
        self._api_url = api_url.rstrip("/")

        self._vision = VisionThread(source=source, api_url=self._api_url)
        self._api = ApiPollThread(api_url=self._api_url, interval_ms=5000)
        self._ws = WebSocketThread(api_url=self._api_url)
        self._redis = RedisSubscriberThread()

        self._vision.frame_ready.connect(self.frame_changed)
        self._vision.stats_ready.connect(self.stats_changed)
        self._vision.session_error.connect(self.session_failed)
        self._vision.session_completed.connect(self.session_completed)

        self._api.status_ready.connect(self.api_status_changed)

        self._ws.event_received.connect(self._on_ws_event)
        self._ws.connected.connect(self.ws_connected)

        self._redis.event_received.connect(self._on_redis_event)
        self._redis.connected.connect(self.redis_connected)

    def start(self):
        self._vision.start()
        self._api.start()
        self._ws.start()
        self._redis.start()

    def start_session(self, name: str, operator: str):
        self._vision.request_start_session(name, operator)

    def stop_session(self):
        self._vision.request_stop_session()

    def reload_configuration(self):
        self._vision.request_config_reload()

    def fetch_engine_config(self) -> dict:
        try:
            req = urllib.request.Request(
                f"{self._api_url}/engine/config",
                headers={"Accept": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                return json.loads(resp.read().decode())
        except Exception:
            return {}

    def fetch_engine_schema(self) -> dict:
        try:
            req = urllib.request.Request(
                f"{self._api_url}/engine/schema",
                headers={"Accept": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                return json.loads(resp.read().decode())
        except Exception:
            return {}

    def push_engine_config(self, section: str, patch: dict) -> bool:
        try:
            payload = json.dumps({"section": section, "patch": patch}).encode()
            req = urllib.request.Request(
                f"{self._api_url}/engine/config",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="PUT",
            )
            with urllib.request.urlopen(req, timeout=5):
                return True
        except Exception:
            return False

    def delete_session(self, session_id: str) -> bool:
        try:
            req = urllib.request.Request(
                f"{self._api_url}/session/{session_id}",
                method="DELETE",
            )
            with urllib.request.urlopen(req, timeout=5):
                return True
        except Exception:
            return False

    def _on_ws_event(self, data: dict):
        self.realtime_event.emit(data)
        event_type = data.get("type", "")

        if event_type == "session_started":
            self.session_completed.emit("started", data.get("name", ""))
        elif event_type == "session_stopped":
            self.session_completed.emit("stopped", "")
        elif event_type == "config_updated":
            self.engine_config_changed.emit(data)

    def _on_redis_event(self, data: dict):
        self.realtime_event.emit(data)
        event_type = data.get("type", "")

        if event_type == "session_started":
            self.session_completed.emit("started", data.get("name", ""))
        elif event_type == "session_stopped":
            self.session_completed.emit("stopped", "")
        elif event_type == "config_updated":
            self.engine_config_changed.emit(data)

    def update_api_url(self, new_url: str):
        self._api_url = new_url.rstrip("/")
        self._api.update_url(self._api_url)
        self._ws.update_url(self._api_url)

    def shutdown(self):
        self._vision.stop()
        self._api.stop()
        self._ws.stop()
        self._redis.stop()
