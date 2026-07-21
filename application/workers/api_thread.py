import json
import time
import urllib.request
from typing import Optional

from PyQt6.QtCore import QThread, pyqtSignal


class ApiPollThread(QThread):
    """
    Polls the Express.js API in a background thread for system status.
    Emits status_ready(dict) with connection state and session info.
    Never blocks the main GUI thread.
    """

    status_ready = pyqtSignal(dict)

    def __init__(self, api_url: str = "http://localhost:3000", interval_ms: int = 5000, parent=None):
        super().__init__(parent)
        self.api_url = api_url.rstrip("/")
        self.interval = interval_ms / 1000.0
        self._running = True

    def run(self):
        while self._running:
            try:
                req = urllib.request.Request(
                    f"{self.api_url}/session",
                    method="GET",
                    headers={"Accept": "application/json"},
                )
                with urllib.request.urlopen(req, timeout=3) as resp:
                    data = json.loads(resp.read().decode())
                    data["api_connected"] = True
                    self.status_ready.emit(data)
            except Exception:
                self.status_ready.emit({"api_connected": False})

            for _ in range(int(self.interval * 10)):
                if not self._running:
                    return
                time.sleep(0.1)

    def stop(self):
        self._running = False
        self.wait(3000)
