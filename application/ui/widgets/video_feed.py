from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from application.ui.theme import ThemeManager


class VideoFeed(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setStyleSheet(
            f"QFrame#card {{ background-color: #09090b; border: 1px solid {ThemeManager.card_border()}; border-radius: 12px; }}"
        )
        self.setMinimumSize(480, 320)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._video_label = QLabel()
        self._video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._video_label.setStyleSheet("background-color: transparent;")
        layout.addWidget(self._video_label, 1)

        bar = QWidget()
        bar.setStyleSheet("background-color: rgba(0,0,0,0.5);")
        bar.setFixedHeight(44)
        bar_layout = QHBoxLayout(bar)
        bar_layout.setContentsMargins(16, 0, 16, 0)

        live_badge = QWidget()
        live_badge.setStyleSheet("background-color: rgba(0,0,0,0.6); border-radius: 4px; padding: 2px 8px;")
        live_lo = QHBoxLayout(live_badge)
        live_lo.setContentsMargins(6, 2, 8, 2)
        live_lo.setSpacing(4)
        live_dot = QLabel()
        live_dot.setStyleSheet("background-color: #ef4444; border-radius: 3px; min-width: 6px; max-width: 6px; min-height: 6px; max-height: 6px;")
        live_lo.addWidget(live_dot)
        live_text = QLabel("LIVE")
        live_text.setStyleSheet("color: #ef4444; font-size: 11px; font-weight: 700;")
        live_lo.addWidget(live_text)
        bar_layout.addWidget(live_badge)

        bar_layout.addStretch()

        self._count_overlay = QLabel("0")
        self._count_overlay.setStyleSheet(
            "color: #ffffff; font-size: 20px; font-weight: 700; font-family: monospace;"
        )
        bar_layout.addWidget(self._count_overlay)
        layout.addWidget(bar)

    def set_frame(self, qimage: QImage):
        pixmap = QPixmap.fromImage(qimage)
        scaled = pixmap.scaled(
            self._video_label.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self._video_label.setPixmap(scaled)

    def set_count_overlay(self, count: int):
        self._count_overlay.setText(str(count))
