from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QStackedWidget, QVBoxLayout, QWidget

from qfluentwidgets import Pivot

from application.ui.config_editor.config_manager import ConfigManager
from application.ui.config_editor.dynamic_form import DynamicConfigPage
from configs.schema import DetectorConfig, TrackerConfig, CounterConfig


class TuningPage(QWidget):
    config_saved = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._managers = []
        self._page_map = {}
        self._build()

    def _build(self):
        # 1. Main layout: breathable but tight margins, no nested spacing bloat
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)  # Clean, consistent outer margin
        layout.setSpacing(16)

        # 2. Replace QTabWidget with Fluent Pivot (borderless, modern tab bar)
        self.pivot = Pivot(self)
        
        # 3. Stacked widget to hold the actual page content without extra frames
        self.stacked_widget = QStackedWidget(self)

        layout.addWidget(self.pivot)
        layout.addWidget(self.stacked_widget)

        # 4. Configuration definitions
        configs = [
            (
                "detector", "Detector", "Detector Configuration",
                "Tune detection model, confidence thresholds, inference settings.",
                "configs/detector.yaml", DetectorConfig
            ),
            (
                "tracker", "Tracker", "Tracker Configuration",
                "Adjust tracking activation, buffer size, matching thresholds.",
                "configs/tracker.yaml", TrackerConfig
            ),
            (
                "counter", "Counter", "Counter Configuration",
                "Set counting mode (line/polygon/zone), define region coordinates.",
                "configs/counter.yaml", CounterConfig
            ),
        ]

        # 5. Build pages and link Pivot to StackedWidget
        for i, (route_key, tab_name, title, desc, path, schema) in enumerate(configs):
            mgr = ConfigManager(path, schema)
            
            # Forward the config_saved signal cleanly
            mgr.config_saved.connect(self.config_saved.emit)
            self._managers.append(mgr)
            
            # Create the page
            page = DynamicConfigPage(title, desc, mgr)
            self.stacked_widget.addWidget(page)
            self._page_map[route_key] = page
            
            # Add to Pivot
            self.pivot.addItem(
                routeKey=route_key,
                text=tab_name,
                onClick=lambda _, k=route_key: self.stacked_widget.setCurrentWidget(self._page_map[k])
            )
            
            # Select the first tab by default
            if i == 0:
                self.pivot.setCurrentItem(route_key)