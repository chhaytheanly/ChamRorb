from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtWidgets import QVBoxLayout, QWidget, QScrollArea, QFrame

from application.ui.config_editor.config_manager import ConfigManager
from application.ui.config_editor.dynamic_form import DynamicConfigPage
from configs.schema import DetectorConfig, TrackerConfig, CounterConfig
from application.ui.components import PageHeader


class TuningPage(QWidget):
    config_saved = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._managers = []
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        layout.addWidget(PageHeader(
            "Engine Tuning",
            "Configure detector, tracker, and counter parameters for the vision pipeline.",
        ))

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea { 
                border: none; 
                background: transparent; 
            }
            QScrollArea > QWidget > QWidget {
                background: transparent;
            }
        """)
        scroll.viewport().setStyleSheet("background: transparent;")

        scroll_content = QWidget()
        scroll_content.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(scroll_content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(24) 

        configs = [
            {
                "title": "Detector Configuration",
                "desc": "Tune detection model, confidence thresholds, and inference settings.",
                "path": "configs/detector.yaml",
                "schema": DetectorConfig,
            },
            {
                "title": "Tracker Configuration",
                "desc": "Adjust tracking activation, buffer size, and matching thresholds.",
                "path": "configs/tracker.yaml",
                "schema": TrackerConfig,
            },
            {
                "title": "Counter Configuration",
                "desc": "Set counting mode (line/polygon/zone) and define region coordinates.",
                "path": "configs/counter.yaml",
                "schema": CounterConfig,
            },
        ]

        for cfg in configs:
            cm = ConfigManager(cfg["path"], cfg["schema"])
            cm.config_saved.connect(lambda path, key=cfg["title"]: self.config_saved.emit(f"{key}: {path}"))
            self._managers.append(cm)

            page = DynamicConfigPage(
                title=cfg["title"],
                description=cfg["desc"],
                config_manager=cm,
            )
            
            content_layout.addWidget(page)

        content_layout.addStretch()
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll, 1)