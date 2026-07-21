from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from application.ui.style import stat_card_css
from application.ui.theme import ThemeManager


class StatCard(QFrame):
    def __init__(self, title: str, value: str = "—", unit: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("stat-card")
        self.setStyleSheet(stat_card_css())
        self._title = title
        self._unit = unit

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(4)

        lbl = QLabel(title.upper())
        lbl.setStyleSheet(f"font-size: 10px; font-weight: 600; color: {ThemeManager.text_muted()}; letter-spacing: 1px;")
        layout.addWidget(lbl)

        value_row = QHBoxLayout()
        value_row.setSpacing(4)

        self._value = QLabel(value)
        self._value.setStyleSheet(f"font-size: 28px; font-weight: 700; color: {ThemeManager.text_primary()}; font-family: monospace;")
        value_row.addWidget(self._value)

        if unit:
            u = QLabel(unit)
            u.setStyleSheet(f"font-size: 12px; color: {ThemeManager.text_muted()}; font-family: monospace; padding-top: 6px;")
            value_row.addWidget(u)

        value_row.addStretch()
        layout.addLayout(value_row)

    def set_value(self, value: str):
        self._value.setText(value)


class StatGrid(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._stats = {}
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        for key, title, unit in [
            ("fps", "FPS", ""),
            ("infer", "INFER", "ms"),
            ("tracks", "TRACKS", ""),
            ("detect", "DETECT", ""),
        ]:
            card = StatCard(title, "0", unit)
            self._stats[key] = card
            layout.addWidget(card)

    def update(self, data: dict):
        mapping = {
            "fps": ("fps", lambda v: f"{v:.1f}"),
            "infer": ("inference_ms", lambda v: f"{v:.1f}"),
            "tracks": ("tracks", str),
            "detect": ("detect", str),
        }
        for key, (src_key, fmt) in mapping.items():
            if src_key in data:
                self._stats[key].set_value(fmt(data[src_key]))
            if src_key == "raw_detections" and "filtered_detections" in data:
                self._stats["detect"].set_value(f"{data['raw_detections']}/{data['filtered_detections']}")
