import json
import time
import urllib.parse

from PyQt6.QtCore import QThread, pyqtSignal

try:
    import websocket
except ImportError:
    websocket = None


class WebSocketThread(QThread):

    event_received = pyqtSignal(dict)
    connected = pyqtSignal(bool)

    def __init__(self, api_url: str = "http://localhost:3000", parent=None):
        super().__init__(parent)
        self.api_url = api_url.rstrip("/")
        self._running = True
        self._ws = None

    def update_url(self, new_url: str):
        self.api_url = new_url.rstrip("/")
        if self._ws:
            try:
                self._ws.close()
            except Exception:
                pass

    def _build_ws_url(self) -> str:
        parsed = urllib.parse.urlparse(self.api_url)
        scheme = "wss" if parsed.scheme == "https" else "ws"
        return f"{scheme}://{parsed.netloc}"

    def run(self):
        if websocket is None:
            self.connected.emit(False)
            return

        while self._running:
            try:
                url = self._build_ws_url()
                self._ws = websocket.WebSocketApp(
                    url,
                    on_open=self._on_open,
                    on_message=self._on_message,
                    on_error=self._on_error,
                    on_close=self._on_close,
                )
                self._ws.run_forever(ping_interval=30, ping_timeout=10)
            except Exception:
                pass

            if self._running:
                time.sleep(3)

    def _on_open(self, ws):
        self.connected.emit(True)

    def _on_message(self, ws, message):
        try:
            data = json.loads(message)
            self.event_received.emit(data)
        except (json.JSONDecodeError, TypeError):
            pass

    def _on_error(self, ws, error):
        self.connected.emit(False)

    def _on_close(self, ws, close_status_code, close_msg):
        self.connected.emit(False)

    def stop(self):
        self._running = False
        if self._ws:
            try:
                self._ws.close()
            except Exception:
                pass
        self.wait(3000)
