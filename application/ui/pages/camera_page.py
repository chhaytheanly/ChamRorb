from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QVBoxLayout, QWidget

from application.ui.config_editor.config_manager import ConfigManager
from application.ui.config_editor.dynamic_form import DynamicConfigPage
from configs.schema import CameraConfig


class CameraPage(QWidget):
    config_saved = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)

        cm = ConfigManager("configs/camera.yaml", CameraConfig)
        cm.config_saved.connect(lambda p: self.config_saved.emit(p))
        page = DynamicConfigPage(
            "Camera Configuration",
            "Adjust resolution, FPS, exposure, and white balance settings.",
            cm,
        )
        layout.addWidget(page)
