from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QTabWidget, QVBoxLayout, QWidget

from application.ui.config_editor.config_manager import ConfigManager
from application.ui.config_editor.dynamic_form import DynamicConfigPage
from configs.schema import DetectorConfig, TrackerConfig, CounterConfig


class TuningPage(QWidget):
    config_saved = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._managers = []
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane { border: none; background: transparent; }
            QTabBar::tab {
                padding: 8px 20px;
                font-size: 13px;
                font-weight: 500;
            }
        """)

        configs = [
            ("Detector", "Detector Configuration",
             "Tune detection model, confidence thresholds, inference settings.",
             "configs/detector.yaml", DetectorConfig),
            ("Tracker", "Tracker Configuration",
             "Adjust tracking activation, buffer size, matching thresholds.",
             "configs/tracker.yaml", TrackerConfig),
            ("Counter", "Counter Configuration",
             "Set counting mode (line/polygon/zone), define region coordinates.",
             "configs/counter.yaml", CounterConfig),
        ]

        for tab_name, title, desc, path, schema in configs:
            mgr = ConfigManager(path, schema)
            mgr.config_saved.connect(lambda p: self.config_saved.emit(p))
            self._managers.append(mgr)
            page = DynamicConfigPage(title, desc, mgr)
            tabs.addTab(page, tab_name)

        layout.addWidget(tabs)
