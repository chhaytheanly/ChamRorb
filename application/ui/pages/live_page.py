from PyQt6.QtGui import QImage
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QVBoxLayout, QWidget

from application.ui.components import PageHeader, StatCard, VideoFeed


class LiveCountPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)
        layout.addWidget(PageHeader("Live count", "Annotated camera output and current engine performance."))
        body = QHBoxLayout()
        body.setSpacing(20)
        self.video = VideoFeed(self)
        body.addWidget(self.video, 3)
        metrics = QWidget(self)
        grid = QGridLayout(metrics)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(12)
        self.cards = {
            "count": StatCard("Live count", "0"), "fps": StatCard("Frame rate", "0", "fps"),
            "inference_ms": StatCard("Inference", "0", "ms"), "tracks": StatCard("Active tracks", "0"),
        }
        for index, card in enumerate(self.cards.values()):
            grid.addWidget(card, index // 2, index % 2)
        body.addWidget(metrics, 2)
        layout.addLayout(body, 1)

    def on_frame(self, image: QImage):
        self.video.set_frame(image)

    def on_stats(self, stats: dict):
        for key, card in self.cards.items():
            value = stats.get(key, 0)
            card.set_value(f"{value:.1f}" if key in {"fps", "inference_ms"} else str(value))
        self.video.set_count(stats.get("count", 0))
