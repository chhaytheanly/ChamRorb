"""Background retrieval of session history from the existing API."""

import json
import urllib.request

from PyQt6.QtCore import QThread, pyqtSignal


class SessionListThread(QThread):
    sessions_ready = pyqtSignal(list)
    failed = pyqtSignal(str)

    def __init__(self, api_url: str, parent=None):
        super().__init__(parent)
        self.api_url = api_url.rstrip("/")

    def run(self):
        try:
            request = urllib.request.Request(
                f"{self.api_url}/session", headers={"Accept": "application/json"}
            )
            with urllib.request.urlopen(request, timeout=5) as response:
                self.sessions_ready.emit(json.loads(response.read().decode("utf-8")))
        except Exception as error:
            self.failed.emit(str(error))
