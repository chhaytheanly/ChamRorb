from datetime import datetime

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QImage
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget
from qfluentwidgets import CardWidget, PrimaryPushButton, PushButton, StrongBodyLabel

from application.ui.components import (
    ConnectionIndicator,
    FontSize,
    MiniStat,
    PageHeader,
    Spacing,
    StatCard,
    StatusPill,
    VideoFeed,
    get_theme_color,
)


class DashboardPage(QWidget):
    start_requested = pyqtSignal()
    stop_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._last_count = 0
        self._last_running = False
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.PAGE, Spacing.PAGE, Spacing.PAGE, Spacing.PAGE)
        layout.setSpacing(20)

        layout.addWidget(
            PageHeader(
                "Operations dashboard",
                "Monitor the live counter and control the active production session.",
            )
        )

        content = QHBoxLayout()
        content.setSpacing(20)

        left = QVBoxLayout()
        self.video = VideoFeed(self)
        left.addWidget(self.video, 1)

        self.events = CardWidget(self)
        self.events.setMinimumHeight(170)
        event_layout = QVBoxLayout(self.events)
        event_layout.setContentsMargins(18, 14, 18, 14)
        event_layout.addWidget(StrongBodyLabel("Recent count activity", self.events))
        self.event_text = QLabel("No count activity yet", self.events)
        self.event_text.setStyleSheet(f"color: {get_theme_color('text_secondary')};")
        self.event_text.setWordWrap(True)
        event_layout.addWidget(self.event_text)
        event_layout.addStretch()
        left.addWidget(self.events)
        content.addLayout(left, 3)

        side = QVBoxLayout()

        self.session = CardWidget(self)
        sl = QVBoxLayout(self.session)
        sl.setContentsMargins(18, 14, 18, 14)
        sl.addWidget(StrongBodyLabel("Active session", self.session))
        self.session_name = QLabel("No active session", self.session)
        self.session_name.setStyleSheet(
            f"font-size: {FontSize.SUBTITLE}px; font-weight: 600; color: {get_theme_color('text_primary')};"
        )
        self.session_id = QLabel("Start a session to begin recording.", self.session)
        self.session_id.setStyleSheet(f"color: {get_theme_color('text_secondary')};")
        self.session_id.setTextInteractionFlags(
            self.session_id.textInteractionFlags()
            | self.session_id.textInteractionFlags().TextSelectableByMouse
        )
        sl.addWidget(self.session_name)
        sl.addWidget(self.session_id)
        side.addWidget(self.session)

        self.count = StatCard("Total count", "0")
        side.addWidget(self.count)

        perf_card = CardWidget(self)
        perf_layout = QVBoxLayout(perf_card)
        perf_layout.setContentsMargins(18, 14, 18, 14)
        perf_layout.addWidget(StrongBodyLabel("Performance", perf_card))
        self.fps_stat = MiniStat("FPS")
        self.inference_stat = MiniStat("Inference")
        self.tracks_stat = MiniStat("Tracks")
        self.frames_stat = MiniStat("Frames")
        self.uptime_stat = MiniStat("Uptime")
        perf_layout.addWidget(self.fps_stat)
        perf_layout.addWidget(self.inference_stat)
        perf_layout.addWidget(self.tracks_stat)
        perf_layout.addWidget(self.frames_stat)
        perf_layout.addWidget(self.uptime_stat)
        side.addWidget(perf_card)

        status = CardWidget(self)
        status_layout = QVBoxLayout(status)
        status_layout.setContentsMargins(18, 14, 18, 14)
        status_layout.addWidget(StrongBodyLabel("System status", status))
        self.camera_status = StatusPill("Camera", status)
        self.redis_status = StatusPill("Redis", status)
        self.api_indicator = ConnectionIndicator("API", status)
        self.ws_indicator = ConnectionIndicator("WebSocket", status)
        status_layout.addWidget(self.camera_status)
        status_layout.addWidget(self.redis_status)
        status_layout.addWidget(self.api_indicator)
        status_layout.addWidget(self.ws_indicator)
        side.addWidget(status)

        actions = CardWidget(self)
        action_layout = QVBoxLayout(actions)
        action_layout.setContentsMargins(18, 14, 18, 14)
        action_layout.addWidget(StrongBodyLabel("Session controls", actions))
        self.start_button = PrimaryPushButton("Start session", actions)
        self.stop_button = PushButton("Stop session", actions)
        self.stop_button.setEnabled(False)
        self.start_button.clicked.connect(self.start_requested)
        self.stop_button.clicked.connect(self.stop_requested)
        action_layout.addWidget(self.start_button)
        action_layout.addWidget(self.stop_button)
        side.addWidget(actions)
        side.addStretch()

        content.addLayout(side, 1)
        layout.addLayout(content, 1)

        self._apply_theme()

    def _apply_theme(self):
        self.event_text.setStyleSheet(f"color: {get_theme_color('text_secondary')}; background: transparent;")
        self.session_name.setStyleSheet(
            f"font-size: {FontSize.SUBTITLE}px; font-weight: 600; color: {get_theme_color('text_primary')}; background: transparent;"
        )
        self.session_id.setStyleSheet(f"color: {get_theme_color('text_secondary')}; background: transparent;")

    def on_frame(self, image: QImage):
        self.video.set_frame(image)

    def on_stats(self, stats: dict):
        if "error" in stats:
            return

        count = stats.get("count", 0)
        self.count.set_value(str(count))
        self.video.set_count(count)

        self.camera_status.set_connected(stats.get("camera_connected", False))
        self.redis_status.set_connected(stats.get("redis_connected", False))

        self.fps_stat.set_value(f"{stats.get('fps', 0):.1f}")
        self.inference_stat.set_value(f"{stats.get('inference_ms', 0):.1f} ms")
        self.tracks_stat.set_value(str(stats.get("tracks", 0)))
        self.frames_stat.set_value(str(stats.get("frame_count", 0)))

        uptime = stats.get("uptime", 0)
        hours, remainder = divmod(uptime, 3600)
        minutes, seconds = divmod(remainder, 60)
        self.uptime_stat.set_value(f"{int(hours):02d}:{int(minutes):02d}:{int(seconds):02d}")

        active = stats.get("running", False)
        self.start_button.setEnabled(not active)
        self.stop_button.setEnabled(active)
        self.session_name.setText(stats.get("session_name") or "No active session")
        self.session_id.setText(
            stats.get("session_id") or "Start a session to begin recording."
        )

        if active != self._last_running:
            self._last_running = active
            self._last_count = count

        if count != self._last_count:
            delta = count - self._last_count
            self.event_text.setText(
                f"{datetime.now():%H:%M:%S}  \u2022  Count changed by {delta:+d}; total is {count}."
            )
            self._last_count = count

    def set_api_status(self, connected: bool):
        self.api_indicator.set_status(connected)

    def set_ws_status(self, connected: bool):
        self.ws_indicator.set_status(connected)
