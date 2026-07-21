from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage
from PyQt6.QtWidgets import QDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QVBoxLayout, QWidget

from qfluentwidgets import (
    FluentIcon as FIF,
    InfoBar,
    InfoBarPosition,
    LineEdit,
    MSFluentWindow,
    NavigationItemPosition,
    PrimaryPushButton,
    PushButton,
    Theme,
    setTheme,
    setThemeColor,
)

from application.ui.pages.camera_page import CameraPage
from application.ui.pages.dashboard_page import DashboardPage
from application.ui.pages.history_page import HistoryPage
from application.ui.pages.live_page import LiveCountPage
from application.ui.pages.settings_page import SettingsPage
from application.ui.pages.tuning_page import TuningPage
from application.controllers import ApplicationController
from application.workers.session_thread import SessionListThread


def _icon(name: str, fallback):
    return getattr(FIF, name, fallback)


class StartSessionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Start Session")
        self.setModal(True)
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel("Create a new counting session")
        title.setStyleSheet("font-size: 18px; font-weight: 700;")
        layout.addWidget(title)

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form.setFormAlignment(Qt.AlignmentFlag.AlignTop)
        form.setHorizontalSpacing(14)
        form.setVerticalSpacing(12)

        self.name_input = LineEdit(self)
        self.name_input.setText("PyQt Session")
        self.name_input.setPlaceholderText("Session name")
        form.addRow("Session name", self.name_input)

        self.operator_input = LineEdit(self)
        self.operator_input.setText("local")
        self.operator_input.setPlaceholderText("Operator")
        form.addRow("Operator", self.operator_input)

        layout.addLayout(form)

        button_row = QHBoxLayout()
        button_row.addStretch(1)

        cancel_button = PushButton("Cancel", self)
        cancel_button.clicked.connect(self.reject)
        button_row.addWidget(cancel_button)

        start_button = PrimaryPushButton("Start Session", self)
        start_button.clicked.connect(self.accept)
        button_row.addWidget(start_button)

        layout.addLayout(button_row)

    def values(self) -> tuple[str, str]:
        return self.name_input.text().strip(), self.operator_input.text().strip()


class MainWindow(MSFluentWindow):
    def __init__(self, source: str = "realsense", api_url: str = "http://localhost:3000", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Jetson Fastener Counter - PyFarm")
        self.setMinimumSize(1024, 768)

        self._source = source
        self._api_url = api_url.rstrip("/")
        self._dark_mode = False
        self._pages: dict[str, QWidget] = {}

        setTheme(Theme.LIGHT)
        setThemeColor("#2563eb")

        self._build_pages()
        self._build_navigation()
        self._start_threads()
        self._set_status("Ready")

    def _build_pages(self):
        self.dashboard_page = DashboardPage()
        self.live_page = LiveCountPage()
        self.history_page = HistoryPage()
        self.tuning_page = TuningPage()
        self.camera_page = CameraPage()
        self.settings_page = SettingsPage()

        self.dashboard_page.setObjectName("dashboard")
        self.live_page.setObjectName("live")
        self.history_page.setObjectName("history")
        self.tuning_page.setObjectName("tuning")
        self.camera_page.setObjectName("camera")
        self.settings_page.setObjectName("settings")

        self.dashboard_page.start_requested.connect(self._request_start_session)
        self.dashboard_page.stop_requested.connect(self._request_stop_session)
        self.tuning_page.config_saved.connect(self._on_config_saved)
        self.camera_page.config_saved.connect(self._on_config_saved)
        self.history_page.refresh_requested.connect(self._load_history)

        self._pages = {
            "dashboard": self.dashboard_page,
            "live": self.live_page,
            "history": self.history_page,
            "tuning": self.tuning_page,
            "camera": self.camera_page,
            "settings": self.settings_page,
        }

    def _build_navigation(self):
        self.addSubInterface(self.dashboard_page, _icon("HOME", FIF.SETTING), "Dashboard")
        self.addSubInterface(self.live_page, _icon("PLAY", FIF.SETTING), "Live Count")
        self.addSubInterface(self.history_page, _icon("HISTORY", FIF.SETTING), "History")
        self.addSubInterface(self.tuning_page, _icon("SETTING", FIF.SETTING), "Engine Tuning", NavigationItemPosition.BOTTOM)
        self.addSubInterface(self.camera_page, _icon("VIDEO", FIF.SETTING), "Camera Setup", NavigationItemPosition.BOTTOM)
        self.addSubInterface(self.settings_page, _icon("SETTING", FIF.SETTING), "Settings", NavigationItemPosition.BOTTOM)

        self.navigationInterface.addItem(
            routeKey="theme-toggle",
            icon=_icon("BRUSH", FIF.SETTING),
            text="Theme",
            onClick=self._toggle_theme,
            selectable=False,
            position=NavigationItemPosition.BOTTOM,
        )

        self.navigationInterface.setCurrentItem(self.dashboard_page.objectName())

    def _start_threads(self):
        self.controller = ApplicationController(self._source, self._api_url, self)
        self.controller.frame_changed.connect(self._on_frame_ready)
        self.controller.stats_changed.connect(self._on_stats_ready)
        self.controller.api_status_changed.connect(self._on_api_status)
        self.controller.session_failed.connect(self._on_session_error)
        self.controller.session_completed.connect(self._on_session_completed)
        self.controller.start()

    def _toggle_theme(self):
        self._dark_mode = not self._dark_mode
        setTheme(Theme.DARK if self._dark_mode else Theme.LIGHT)
        self._set_status("Dark mode enabled" if self._dark_mode else "Light mode enabled")

    def _set_status(self, message: str):
        """Expose lightweight status text without adding a legacy QStatusBar."""
        self.setStatusTip(message)

    def _on_frame_ready(self, qimage: QImage):
        self.dashboard_page.on_frame(qimage)
        self.live_page.on_frame(qimage)

    def _on_stats_ready(self, stats: dict):
        if "error" in stats:
            self._set_status(f"Error: {stats['error']}")
            return

        self.dashboard_page.on_stats(stats)
        self.live_page.on_stats(stats)

        count = stats.get("count", 0)
        fps = stats.get("fps", 0)
        camera_connected = stats.get("camera_connected", False)
        redis_connected = stats.get("redis_connected", False)
        self._set_status(
            f"Count {count} | FPS {fps} | Camera {'online' if camera_connected else 'offline'} | Redis {'online' if redis_connected else 'offline'}"
        )

    def _on_api_status(self, data: dict):
        if data.get("api_connected", False):
            self._set_status("API connected")

    def _request_start_session(self, name: str = "PyQt Session", operator: str = "local"):
        dialog = StartSessionDialog(self)
        dialog.name_input.setText(name)
        dialog.operator_input.setText(operator)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        session_name, session_operator = dialog.values()
        if not session_name:
            return

        self.dashboard_page.start_button.setEnabled(False)
        self.controller.start_session(session_name, session_operator)
        InfoBar.info(
            title="Starting session",
            content=f"Creating {session_name}…",
            orient=Qt.Orientation.Horizontal,
            isClosable=True,
            position=InfoBarPosition.TOP_RIGHT,
            duration=3000,
            parent=self,
        )

    def _request_stop_session(self):
        self.dashboard_page.stop_button.setEnabled(False)
        self.controller.stop_session()
        InfoBar.warning(
            title="Session stop requested",
            content="The active session is being stopped.",
            orient=Qt.Orientation.Horizontal,
            isClosable=True,
            position=InfoBarPosition.TOP_RIGHT,
            duration=3000,
            parent=self,
        )

    def _on_config_saved(self, path: str):
        self.controller.reload_configuration()
        InfoBar.success(
            title="Configuration saved",
            content=path,
            orient=Qt.Orientation.Horizontal,
            isClosable=True,
            position=InfoBarPosition.TOP_RIGHT,
            duration=3000,
            parent=self,
        )

    def _on_session_error(self, message: str):
        InfoBar.error(
            title="Session error",
            content=message,
            orient=Qt.Orientation.Horizontal,
            isClosable=True,
            position=InfoBarPosition.TOP_RIGHT,
            duration=5000,
            parent=self,
        )

    def _on_session_completed(self, action: str, name: str):
        if action == "started":
            title, content = "Session started", f"{name} is now active."
        else:
            title, content = "Session stopped", "The active session has been closed."
        InfoBar.success(title=title, content=content, orient=Qt.Orientation.Horizontal,
                        isClosable=True, position=InfoBarPosition.TOP_RIGHT, duration=3000, parent=self)
        self._load_history()

    def _load_history(self):
        if hasattr(self, "_history_thread") and self._history_thread.isRunning():
            return
        self.history_page.set_loading(True)
        self._history_thread = SessionListThread(self._api_url, self)
        self._history_thread.sessions_ready.connect(self._on_history_loaded)
        self._history_thread.failed.connect(self._on_history_failed)
        self._history_thread.start()

    def _on_history_loaded(self, sessions: list):
        self.history_page.set_loading(False)
        self.history_page.set_sessions(sessions)

    def _on_history_failed(self, message: str):
        self.history_page.set_loading(False)
        InfoBar.error(title="Could not load history", content=message, orient=Qt.Orientation.Horizontal,
                      isClosable=True, position=InfoBarPosition.TOP_RIGHT, duration=5000, parent=self)

    def closeEvent(self, event):
        self.controller.shutdown()
        event.accept()


FluentMainWindow = MainWindow
FluentWindow = MainWindow
