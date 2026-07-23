from PyQt6.QtGui import QImage
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QVBoxLayout, QWidget
from qfluentwidgets import CardWidget, StrongBodyLabel

from application.ui.components import PageHeader, Spacing, StatCard, VideoFeed


class LiveCountPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.PAGE, Spacing.PAGE, Spacing.PAGE, Spacing.PAGE)
        layout.setSpacing(20)

        layout.addWidget(
            PageHeader(
                "Live count",
                "Annotated camera output and current engine performance.",
            )
        )

        body = QHBoxLayout()
        body.setSpacing(20)

        self.video = VideoFeed(self)
        body.addWidget(self.video, 3)

        right = QVBoxLayout()
        right.setSpacing(12)

        perf_card = CardWidget(self)
        perf_layout = QVBoxLayout(perf_card)
        perf_layout.setContentsMargins(18, 14, 18, 14)
        perf_layout.addWidget(StrongBodyLabel("Engine performance", perf_card))

        grid = QGridLayout()
        grid.setSpacing(12)
        self.cards = {
            "count": StatCard("Live count", "0"),
            "fps": StatCard("Frame rate", "0", "fps"),
            "inference_ms": StatCard("Inference", "0", "ms"),
            "tracks": StatCard("Active tracks", "0"),
        }
        for index, card in enumerate(self.cards.values()):
            grid.addWidget(card, index // 2, index % 2)
        perf_layout.addLayout(grid)
        right.addWidget(perf_card)

        model_card = CardWidget(self)
        model_layout = QVBoxLayout(model_card)
        model_layout.setContentsMargins(18, 14, 18, 14)
        model_layout.addWidget(StrongBodyLabel("Model info", model_card))

        from application.ui.components import MiniStat

        self.model_name = MiniStat("Model")
        self.engine_name = MiniStat("Engine")
        self.device_name = MiniStat("Device")
        self.confidence_name = MiniStat("Confidence")
        self.img_size_name = MiniStat("Image size")
        self.counter_mode_name = MiniStat("Counter mode")

        model_layout.addWidget(self.model_name)
        model_layout.addWidget(self.engine_name)
        model_layout.addWidget(self.device_name)
        model_layout.addWidget(self.confidence_name)
        model_layout.addWidget(self.img_size_name)
        model_layout.addWidget(self.counter_mode_name)
        right.addWidget(model_card)

        det_card = CardWidget(self)
        det_layout = QVBoxLayout(det_card)
        det_layout.setContentsMargins(18, 14, 18, 14)
        det_layout.addWidget(StrongBodyLabel("Detection stats", det_card))

        self.raw_det = MiniStat("Raw detections")
        self.filtered_det = MiniStat("Filtered detections")
        self.total_det = MiniStat("Total detections")
        self.frame_count_stat = MiniStat("Frame count")

        det_layout.addWidget(self.raw_det)
        det_layout.addWidget(self.filtered_det)
        det_layout.addWidget(self.total_det)
        det_layout.addWidget(self.frame_count_stat)
        right.addWidget(det_card)

        right.addStretch()
        body.addLayout(right, 2)
        layout.addLayout(body, 1)

    def on_frame(self, image: QImage):
        self.video.set_frame(image)

    def on_stats(self, stats: dict):
        for key, card in self.cards.items():
            value = stats.get(key, 0)
            card.set_value(f"{value:.1f}" if key in {"fps", "inference_ms"} else str(value))
        self.video.set_count(stats.get("count", 0))

        self.model_name.set_value(stats.get("model", "\u2014"))
        self.engine_name.set_value(stats.get("engine", "\u2014"))
        self.device_name.set_value(stats.get("device", "\u2014"))
        self.confidence_name.set_value(str(stats.get("confidence", "\u2014")))
        self.img_size_name.set_value(str(stats.get("img_size", "\u2014")))
        self.counter_mode_name.set_value(stats.get("counter_mode", "\u2014"))

        self.raw_det.set_value(str(stats.get("raw_detections", 0)))
        self.filtered_det.set_value(str(stats.get("filtered_detections", 0)))
        self.total_det.set_value(str(stats.get("total_detections", 0)))
        self.frame_count_stat.set_value(str(stats.get("frame_count", 0)))
