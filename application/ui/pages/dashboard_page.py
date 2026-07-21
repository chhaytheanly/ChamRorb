from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QImage
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
    QDialog,
    QFormLayout,
    QLineEdit,
)

from application.ui.theme import ThemeManager
from application.ui.widgets.stat_card import StatCard, StatGrid
from application.ui.widgets.video_feed import VideoFeed
from application.ui.style import primary_btn_css, destructive_btn_css, outline_btn_css


class EventStream(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._events = []
        self.setObjectName("card")
        self.setStyleSheet(
            f"QWidget#card {{ background-color: {ThemeManager.card_bg()}; border: 1px solid {ThemeManager.card_border()}; border-radius: 12px; }}"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QWidget()
        header.setStyleSheet(
            f"background-color: {ThemeManager.surface()}; border-bottom: 1px solid {ThemeManager.card_border()}; border-radius: 0;"
        )
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(16, 10, 16, 10)
        h = QLabel("Event Stream")
        h.setStyleSheet(f"font-size: 13px; font-weight: 600; color: {ThemeManager.text_primary()};")
        header_layout.addWidget(h)
        header_layout.addStretch()
        layout.addWidget(header)

        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll.setStyleSheet(
            "QScrollArea { border: none; background: transparent; }"
        )
        self._scroll.setFixedHeight(180)

        self._container = QWidget()
        self._container.setStyleSheet("background: transparent;")
        self._event_layout = QVBoxLayout(self._container)
        self._event_layout.setContentsMargins(0, 0, 0, 0)
        self._event_layout.setSpacing(0)
        self._event_layout.addStretch()
        self._scroll.setWidget(self._container)
        layout.addWidget(self._scroll)

    def push_event(self, ts: str, event_type: str, detail: str, count: int):
        self._events.insert(0, (ts, event_type, detail, count))
        if len(self._events) > 50:
            self._events.pop()

        for i in reversed(range(self._event_layout.count())):
            item = self._event_layout.itemAt(i)
            if item and item.widget():
                item.widget().deleteLater()

        for ts_val, etype, det, cnt in self._events:
            row = self._make_row(ts_val, etype, det, cnt)
            self._event_layout.insertWidget(0, row)

        self._event_layout.addStretch()

        sb = self._scroll.verticalScrollBar()
        sb.setValue(sb.minimum())

    def _make_row(self, ts: str, etype: str, detail: str, count: int):
        row = QWidget()
        row.setStyleSheet(f"background: transparent; border-bottom: 1px solid {ThemeManager.card_border()};")
        l = QHBoxLayout(row)
        l.setContentsMargins(16, 8, 16, 8)
        l.setSpacing(12)

        t = QLabel(ts)
        t.setStyleSheet(f"color: {ThemeManager.text_muted()}; font-size: 11px; font-family: monospace;")
        l.addWidget(t)

        e = QLabel(etype)
        e.setStyleSheet("color: #059669; font-size: 11px; font-weight: 600; min-width: 40px;")
        l.addWidget(e)

        l.addStretch()

        c = QLabel(str(count))
        c.setStyleSheet(f"color: {ThemeManager.text_primary()}; font-size: 12px; font-weight: 600; font-family: monospace;")
        l.addWidget(c)

        return row


class DashboardPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._last_count = 0
        self._last_events = []
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        header = QLabel("Dashboard")
        header.setStyleSheet(
            f"font-size: 20px; font-weight: 700; color: {ThemeManager.text_primary()};"
        )
        layout.addWidget(header)

        content = QHBoxLayout()
        content.setSpacing(16)

        left = QVBoxLayout()
        left.setSpacing(16)
        left.setContentsMargins(0, 0, 0, 0)

        self._video = VideoFeed()
        left.addWidget(self._video, 1)

        self._events = EventStream()
        left.addWidget(self._events)

        left_w = QWidget()
        left_w.setLayout(left)
        content.addWidget(left_w, 2)

        right = QVBoxLayout()
        right.setSpacing(16)
        right.setContentsMargins(0, 0, 0, 0)

        # Session card
        self._session_card = QWidget()
        self._session_card.setObjectName("card")
        self._session_card.setStyleSheet(
            f"QWidget#card {{ background-color: {ThemeManager.card_bg()}; border: 1px solid {ThemeManager.card_border()}; border-radius: 12px; }}"
        )
        sc_layout = QVBoxLayout(self._session_card)
        sc_layout.setContentsMargins(20, 16, 20, 16)
        sc_layout.setSpacing(4)
        sc_lbl = QLabel("SESSION")
        sc_lbl.setStyleSheet(f"font-size: 10px; font-weight: 600; color: {ThemeManager.text_muted()}; letter-spacing: 1px;")
        sc_layout.addWidget(sc_lbl)
        self._session_name = QLabel("No active session")
        self._session_name.setStyleSheet(f"font-size: 15px; font-weight: 600; color: {ThemeManager.text_primary()};")
        sc_layout.addWidget(self._session_name)
        self._session_id = QLabel("")
        self._session_id.setStyleSheet(f"font-size: 11px; color: {ThemeManager.text_muted()}; font-family: monospace;")
        self._session_id.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        sc_layout.addWidget(self._session_id)
        right.addWidget(self._session_card)

        # Count card
        self._count_card = StatCard("Total Count", "0")
        right.addWidget(self._count_card)

        # Stats grid
        self._stats = StatGrid()
        right.addWidget(self._stats)

        # Status card
        self._status_card = QWidget()
        self._status_card.setObjectName("card")
        self._status_card.setStyleSheet(
            f"QWidget#card {{ background-color: {ThemeManager.card_bg()}; border: 1px solid {ThemeManager.card_border()}; border-radius: 12px; }}"
        )
        st_layout = QVBoxLayout(self._status_card)
        st_layout.setContentsMargins(20, 16, 20, 16)
        st_layout.setSpacing(10)
        st_lbl = QLabel("SYSTEM STATUS")
        st_lbl.setStyleSheet(f"font-size: 10px; font-weight: 600; color: {ThemeManager.text_muted()}; letter-spacing: 1px;")
        st_layout.addWidget(st_lbl)
        self._cam_status = self._make_status_row("Camera")
        st_layout.addWidget(self._cam_status)
        self._redis_status = self._make_status_row("Redis")
        st_layout.addWidget(self._redis_status)
        right.addWidget(self._status_card)

        # Actions card
        self._actions_card = QWidget()
        self._actions_card.setObjectName("card")
        self._actions_card.setStyleSheet(
            f"QWidget#card {{ background-color: {ThemeManager.card_bg()}; border: 1px solid {ThemeManager.card_border()}; border-radius: 12px; }}"
        )
        ac_layout = QVBoxLayout(self._actions_card)
        ac_layout.setContentsMargins(20, 16, 20, 16)
        ac_layout.setSpacing(10)
        ac_lbl = QLabel("ACTIONS")
        ac_lbl.setStyleSheet(f"font-size: 10px; font-weight: 600; color: {ThemeManager.text_muted()}; letter-spacing: 1px;")
        ac_layout.addWidget(ac_lbl)

        self._start_btn = QPushButton("Start Session")
        self._start_btn.setStyleSheet(primary_btn_css())
        self._start_btn.setMinimumHeight(40)
        self._start_btn.clicked.connect(self._on_start_clicked)
        ac_layout.addWidget(self._start_btn)

        self._stop_btn = QPushButton("Stop Session")
        self._stop_btn.setStyleSheet(destructive_btn_css())
        self._stop_btn.setMinimumHeight(40)
        self._stop_btn.setEnabled(False)
        self._stop_btn.clicked.connect(self._on_stop_clicked)
        ac_layout.addWidget(self._stop_btn)

        right.addWidget(self._actions_card)
        right.addStretch()

        right_w = QWidget()
        right_w.setLayout(right)
        content.addWidget(right_w, 1)

        layout.addLayout(content, 1)

    def _make_status_row(self, label: str):
        row = QWidget()
        row.setStyleSheet("background: transparent;")
        l = QHBoxLayout(row)
        l.setContentsMargins(0, 0, 0, 0)
        l.setSpacing(8)

        dot = QLabel()
        dot.setObjectName(f"dot-{label}")
        dot.setStyleSheet(f"background-color: {ThemeManager.danger()}; border-radius: 4px; min-width: 8px; max-width: 8px; min-height: 8px; max-height: 8px;")
        l.addWidget(dot)

        name = QLabel(label)
        name.setStyleSheet(f"font-size: 13px; color: {ThemeManager.text_primary()};")
        l.addWidget(name)

        l.addStretch()

        val = QLabel("Disconnected")
        val.setObjectName(f"val-{label}")
        val.setStyleSheet(f"font-size: 11px; font-weight: 500; color: {ThemeManager.danger()};")
        l.addWidget(val)

        setattr(self, f"_dot_{label.lower()}", dot)
        setattr(self, f"_val_{label.lower()}", val)
        return row

    def on_stats(self, stats: dict):
        if "error" in stats:
            return

        new_count = stats.get("count", 0)
        if new_count != self._last_count:
            delta = new_count - self._last_count
            from datetime import datetime
            ts = datetime.now().strftime("%H:%M:%S")
            self._events.push_event(ts, "COUNT", f"+{delta}", new_count)
            self._last_count = new_count

        self._count_card.set_value(str(new_count))
        self._video.set_count_overlay(new_count)
        self._stats.update(stats)

        running = stats.get("running", False)
        if running:
            self._session_name.setText(stats.get("session_name", "Active Session"))
            sid = stats.get("session_id", "")
            self._session_id.setText(sid if sid else "")
            self._start_btn.setEnabled(False)
            self._stop_btn.setEnabled(True)
        else:
            self._session_name.setText("No active session")
            self._session_id.setText("")
            self._start_btn.setEnabled(True)
            self._stop_btn.setEnabled(False)

        cam_connected = stats.get("camera_connected", False)
        self._update_status_row("camera", cam_connected)
        redis_connected = stats.get("redis_connected", False)
        self._update_status_row("redis", redis_connected)

    def on_frame(self, qimage: QImage):
        self._video.set_frame(qimage)

    def _update_status_row(self, name: str, connected: bool):
        dot = getattr(self, f"_dot_{name}", None)
        val = getattr(self, f"_val_{name}", None)
        if dot and val:
            color = ThemeManager.success() if connected else ThemeManager.danger()
            dot.setStyleSheet(f"background-color: {color}; border-radius: 4px; min-width: 8px; max-width: 8px; min-height: 8px; max-height: 8px;")
            val.setText("Connected" if connected else "Disconnected")
            val.setStyleSheet(f"font-size: 11px; font-weight: 500; color: {color};")

    def _on_start_clicked(self):
        from PyQt6.QtWidgets import QDialog, QFormLayout, QLineEdit
        dialog = QDialog(self)
        dialog.setWindowTitle("Start Session")
        form = QFormLayout(dialog)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        name_input = QLineEdit("PyQt Session")
        name_input.setMinimumWidth(240)
        operator_input = QLineEdit("local")

        start_btn = QPushButton("Start Session")
        start_btn.setStyleSheet(primary_btn_css())
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet(outline_btn_css())

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(start_btn)

        form.addRow("Session name:", name_input)
        form.addRow("Operator:", operator_input)
        form.addRow(btn_layout)

        start_btn.clicked.connect(dialog.accept)
        cancel_btn.clicked.connect(dialog.reject)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        name = name_input.text().strip()
        operator = operator_input.text().strip()
        if not name:
            return

        self._start_btn.setEnabled(False)
        if hasattr(self, "request_start_session"):
            self.request_start_session(name, operator)

    def _on_stop_clicked(self):
        self._stop_btn.setEnabled(False)
        if hasattr(self, "request_stop_session"):
            self.request_stop_session()

    def set_start_callback(self, cb):
        self.request_start_session = cb

    def set_stop_callback(self, cb):
        self.request_stop_session = cb
