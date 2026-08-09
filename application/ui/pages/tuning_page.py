from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtWidgets import QVBoxLayout, QWidget, QScrollArea, QFrame
from qfluentwidgets import CardWidget, StrongBodyLabel

from application.ui.config_editor.config_manager import ConfigManager
from application.ui.config_editor.dynamic_form import DynamicConfigPage
from src.configs.schema import DetectorConfig, TrackerConfig, CounterConfig
from application.ui.components import FONT_FAMILY, FontSize, Spacing, get_theme_color


class TuningPage(QWidget):
    config_saved = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._managers = []
        self._card_labels = []
        self._build()
        self._apply_theme()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.PAGE, Spacing.PAGE, Spacing.PAGE, Spacing.PAGE)
        layout.setSpacing(Spacing.SECTION)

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
        content_layout.setSpacing(Spacing.SECTION)

        configs = [
            {
                "title": "Detector",
                "desc": "Tune detection model, confidence thresholds, and inference settings.",
                "path": "src/configs/detector.yaml",
                "schema": DetectorConfig,
            },
            {
                "title": "Tracker",
                "desc": "Adjust tracking activation, buffer size, and matching thresholds.",
                "path": "src/configs/tracker.yaml",
                "schema": TrackerConfig,
            },
            {
                "title": "Counter",
                "desc": "Set counting mode (line/polygon/zone) and define region coordinates.",
                "path": "src/configs/counter.yaml",
                "schema": CounterConfig,
            },
        ]

        for cfg in configs:
            cm = ConfigManager(cfg["path"], cfg["schema"])
            cm.config_saved.connect(lambda path, key=cfg["title"]: self.config_saved.emit(f"{key}: {path}"))
            self._managers.append(cm)

            card = CardWidget()
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(16, 12, 16, 8)
            card_layout.setSpacing(4)

            title_lbl = StrongBodyLabel(cfg["title"], card)
            self._card_labels.append(("title", title_lbl))
            card_layout.addWidget(title_lbl)

            desc_lbl = StrongBodyLabel(cfg["desc"], card)
            self._card_labels.append(("desc", desc_lbl))
            card_layout.addWidget(desc_lbl)

            page = DynamicConfigPage(
                title=cfg["title"],
                description=cfg["desc"],
                config_manager=cm,
                show_header=False,
            )
            card_layout.addWidget(page)

            content_layout.addWidget(card)

        content_layout.addStretch()
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll, 1)

    def _apply_theme(self):
        for kind, widget in self._card_labels:
            if kind == "title":
                widget.setStyleSheet(f"font-size: {FontSize.SUBTITLE}px; color: {get_theme_color('text_primary')}; background: transparent;")
            elif kind == "desc":
                widget.setStyleSheet(f"font-size: {FontSize.CAPTION}px; color: {get_theme_color('text_secondary')}; font-weight: 400; background: transparent;")
