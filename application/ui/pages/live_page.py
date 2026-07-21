from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from application.ui.theme import ThemeManager
from application.ui.widgets.video_feed import VideoFeed
from application.ui.widgets.stat_card import StatGrid, StatCard
from application.ui.style import primary_btn_css, destructive_btn_css


class LiveCountPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        header = QLabel("Live Count")
        header.setStyleSheet(
            f"font-size: 20px; font-weight: 700; color: {ThemeManager.text_primary()};"
        )
        layout.addWidget(header)

        content = QHBoxLayout()
        content.setSpacing(16)

        self._video = VideoFeed()
        content.addWidget(self._video, 2)

        right = QVBoxLayout()
        right.setSpacing(12)

        self._live_count = StatCard("Live Count", "0")
        right.addWidget(self._live_count)

        self._stats = StatGrid()
        right.addWidget(self._stats)

        right.addStretch()
        right_w = QWidget()
        right_w.setLayout(right)
        content.addWidget(right_w, 1)

        layout.addLayout(content, 1)

    def on_frame(self, qimage: QImage):
        self._video.set_frame(qimage)

    def on_stats(self, stats: dict):
        self._live_count.set_value(str(stats.get("count", 0)))
        self._video.set_count_overlay(stats.get("count", 0))
        self._stats.update(stats)
