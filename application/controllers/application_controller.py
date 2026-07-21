from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtGui import QImage

from application.workers.api_thread import ApiPollThread
from application.workers.vision_thread import VisionThread


class ApplicationController(QObject):

    frame_changed = pyqtSignal(QImage)
    stats_changed = pyqtSignal(dict)
    api_status_changed = pyqtSignal(dict)
    session_failed = pyqtSignal(str)
    session_completed = pyqtSignal(str, str)

    def __init__(self, source: str, api_url: str, parent=None):
        super().__init__(parent)
        self._vision = VisionThread(source=source, api_url=api_url)
        self._api = ApiPollThread(api_url=api_url, interval_ms=5000)
        self._vision.frame_ready.connect(self.frame_changed)
        self._vision.stats_ready.connect(self.stats_changed)
        self._vision.session_error.connect(self.session_failed)
        self._vision.session_completed.connect(self.session_completed)
        self._api.status_ready.connect(self.api_status_changed)

    def start(self):
        self._vision.start()
        self._api.start()

    def start_session(self, name: str, operator: str):
        self._vision.request_start_session(name, operator)

    def stop_session(self):
        self._vision.request_stop_session()

    def reload_configuration(self):
        self._vision.request_config_reload()

    def shutdown(self):
        self._vision.stop()
        self._api.stop()
