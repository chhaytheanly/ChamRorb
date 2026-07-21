from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget
from qfluentwidgets import BodyLabel, CaptionLabel, CardWidget, StrongBodyLabel, SubtitleLabel


class PageHeader(QWidget):
    def __init__(self, title: str, subtitle: str = "", parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        layout.addWidget(SubtitleLabel(title, self))
        if subtitle:
            caption = BodyLabel(subtitle, self)
            caption.setStyleSheet("color: #757575;")
            caption.setWordWrap(True)
            layout.addWidget(caption)


class StatCard(CardWidget):
    def __init__(self, title: str, value: str = "—", unit: str = "", parent=None):
        super().__init__(parent)
        self.setMinimumHeight(112)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(5)
        label = CaptionLabel(title.upper(), self)
        label.setStyleSheet("font-weight: 600; letter-spacing: 0.8px;")
        layout.addWidget(label)
        row = QHBoxLayout()
        self.value_label = SubtitleLabel(value, self)
        self.value_label.setStyleSheet("font-size: 26px; font-weight: 700;")
        row.addWidget(self.value_label)
        if unit:
            unit_label = CaptionLabel(unit, self)
            row.addWidget(unit_label, alignment=Qt.AlignmentFlag.AlignBottom)
        row.addStretch()
        layout.addLayout(row)

    def set_value(self, value: str):
        self.value_label.setText(value)


class StatusPill(QWidget):
    def __init__(self, name: str, parent=None):
        super().__init__(parent)
        self._name = name
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 5, 10, 5)
        layout.setSpacing(6)
        self.dot = QLabel(self)
        self.dot.setFixedSize(8, 8)
        self.dot.setStyleSheet("background: #d13438; border-radius: 4px;")
        layout.addWidget(self.dot)
        self.label = CaptionLabel(self)
        layout.addWidget(self.label)
        self.set_connected(False)

    def set_connected(self, connected: bool):
        color = "#107c10" if connected else "#d13438"
        self.dot.setStyleSheet(f"background: {color}; border-radius: 4px;")
        self.label.setText(f"{self._name} {'online' if connected else 'offline'}")
        self.setStyleSheet(f"background: {color}18; border: 1px solid {color}55; border-radius: 12px;")


class VideoFeed(CardWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(520, 360)
        self._last_image = QImage()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(1, 1, 1, 1)
        layout.setSpacing(0)
        self.preview = QLabel("Waiting for camera feed", self)
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setStyleSheet("background: #101010; color: #a0a0a0; border-radius: 7px;")
        layout.addWidget(self.preview, 1)
        footer = QWidget(self)
        footer.setStyleSheet("background: #202020; border-bottom-left-radius: 7px; border-bottom-right-radius: 7px;")
        footer.setFixedHeight(38)
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(14, 0, 14, 0)
        live = StrongBodyLabel("● LIVE", footer)
        live.setStyleSheet("color: #ff5f5f;")
        footer_layout.addWidget(live)
        footer_layout.addStretch()
        self.count = StrongBodyLabel("Count 0", footer)
        self.count.setStyleSheet("color: white;")
        footer_layout.addWidget(self.count)
        layout.addWidget(footer)

    def set_frame(self, image: QImage):
        self._last_image = image.copy()
        self._render()

    def set_count(self, count: int):
        self.count.setText(f"Count {count}")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._render()

    def _render(self):
        if self._last_image.isNull() or self.preview.width() < 2:
            return
        pixmap = QPixmap.fromImage(self._last_image).scaled(
            self.preview.size(), Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.preview.setPixmap(pixmap)
