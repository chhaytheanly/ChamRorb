from datetime import datetime

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QImage
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget
from qfluentwidgets import CardWidget, PrimaryPushButton, PushButton, StrongBodyLabel

from application.ui.components import PageHeader, StatCard, StatusPill, VideoFeed


class DashboardPage(QWidget):
    start_requested = pyqtSignal()
    stop_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._last_count = 0
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)
        layout.addWidget(PageHeader("Operations dashboard", "Monitor the live counter and control the active production session."))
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
        self.event_text.setStyleSheet("color: #757575;")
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
        self.session_name.setStyleSheet("font-size: 16px; font-weight: 600;")
        self.session_id = QLabel("Start a session to begin recording.", self.session)
        self.session_id.setStyleSheet("color: #757575;")
        sl.addWidget(self.session_name); sl.addWidget(self.session_id)
        side.addWidget(self.session)
        self.count = StatCard("Total count", "0")
        side.addWidget(self.count)
        self.camera_status = StatusPill("Camera", self)
        self.redis_status = StatusPill("Redis", self)
        status = CardWidget(self)
        status_layout = QVBoxLayout(status)
        status_layout.setContentsMargins(18, 14, 18, 14)
        status_layout.addWidget(StrongBodyLabel("System status", status))
        status_layout.addWidget(self.camera_status); status_layout.addWidget(self.redis_status)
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
        action_layout.addWidget(self.start_button); action_layout.addWidget(self.stop_button)
        side.addWidget(actions); side.addStretch()
        content.addLayout(side, 1)
        layout.addLayout(content, 1)

    def on_frame(self, image: QImage):
        self.video.set_frame(image)

    def on_stats(self, stats: dict):
        count = stats.get("count", 0)
        self.count.set_value(str(count)); self.video.set_count(count)
        self.camera_status.set_connected(stats.get("camera_connected", False))
        self.redis_status.set_connected(stats.get("redis_connected", False))
        active = stats.get("running", False)
        self.start_button.setEnabled(not active); self.stop_button.setEnabled(active)
        self.session_name.setText(stats.get("session_name") or "No active session")
        self.session_id.setText(stats.get("session_id") or "Start a session to begin recording.")
        if count != self._last_count:
            delta = count - self._last_count
            self.event_text.setText(f"{datetime.now():%H:%M:%S}  •  Count changed by {delta:+d}; total is {count}.")
            self._last_count = count
