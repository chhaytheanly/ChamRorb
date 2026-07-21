"""Redis subscriber thread for direct control channel events."""

import json
import threading

from PyQt6.QtCore import QThread, pyqtSignal

try:
    import redis as redis_lib
except ImportError:
    redis_lib = None


class RedisSubscriberThread(QThread):
    """
    Subscribes to the Redis control channel to receive session lifecycle
    and config update events published by the Express.js API.
    This provides a secondary event path alongside WebSocket.
    """

    event_received = pyqtSignal(dict)
    connected = pyqtSignal(bool)

    def __init__(
        self,
        host: str = "localhost",
        port: int = 6379,
        channel: str = "counter.control",
        parent=None,
    ):
        super().__init__(parent)
        self.host = host
        self.port = port
        self.channel = channel
        self._running = True

    def run(self):
        if redis_lib is None:
            self.connected.emit(False)
            return

        try:
            r = redis_lib.Redis(
                host=self.host,
                port=self.port,
                decode_responses=True,
                socket_connect_timeout=5,
            )
            r.ping()
        except Exception:
            self.connected.emit(False)
            return

        try:
            pubsub = r.pubsub()
            pubsub.subscribe(self.channel)
            self.connected.emit(True)

            for message in pubsub.listen():
                if not self._running:
                    break
                if message.get("type") != "message":
                    continue
                try:
                    data = json.loads(message["data"])
                    self.event_received.emit(data)
                except (json.JSONDecodeError, TypeError):
                    pass
        except Exception:
            self.connected.emit(False)

    def stop(self):
        self._running = False
        self.wait(3000)
