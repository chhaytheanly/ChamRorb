from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QVBoxLayout, QWidget

from application.ui.config_editor.config_manager import ConfigManager
from application.ui.config_editor.dynamic_form import DynamicConfigPage
from src.configs.schema import CameraConfig
from application.ui.components import Spacing


class CameraPage(QWidget):
    config_saved = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.PAGE, Spacing.PAGE, Spacing.PAGE, Spacing.PAGE)

        cm = ConfigManager("src/configs/camera.yaml", CameraConfig)
        cm.config_saved.connect(lambda p: self.config_saved.emit(p))
        page = DynamicConfigPage(
            "Camera Configuration",
            "Adjust resolution, FPS, exposure, and white balance settings.",
            cm,
        )
        layout.addWidget(page)
