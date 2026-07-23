from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage
from PyQt6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
)

from qfluentwidgets import (
    FluentIcon as FIF,
    InfoBar,
    InfoBarPosition,
    LineEdit,
    MSFluentWindow,
    PrimaryPushButton,
    PushButton,
    Theme,
    setTheme,
    setThemeColor,
)
from qfluentwidgets.common.icon import toQIcon

from application.ui.pages.camera_page import CameraPage
from application.ui.pages.dashboard_page import DashboardPage
from application.ui.pages.history_page import HistoryPage
from application.ui.pages.live_page import LiveCountPage
from application.ui.pages.settings_page import SettingsPage
from application.ui.pages.tuning_page import TuningPage
from application.controllers import ApplicationController
from application.ui.components import FONT_FAMILY, FontSize, Spacing, get_theme_color
from application.workers.session_thread import SessionListThread


def _icon(name: str, fallback):
    icon = getattr(FIF, name, fallback)
    return toQIcon(icon)


class StartSessionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Start Session")
        self.setModal(True)
        self.setMinimumWidth(420)

        self.setStyleSheet(f"""
            QDialog {{
                background: {get_theme_color('bg_surface')};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        title = QLabel("Create a new counting session")
        title.setStyleSheet(
            f"font-size: {FontSize.TITLE}px; font-weight: 700; "
            f"color: {get_theme_color('text_primary')}; background: transparent;"
        )
        layout.addWidget(title)

        subtitle = QLabel("Fill in the details below to start a new counting session.")
        subtitle.setStyleSheet(
            f"font-size: {FontSize.BODY}px; color: {get_theme_color('text_secondary')}; "
            f"background: transparent;"
        )
        layout.addWidget(subtitle)

        form_frame = QFrame()
        form_frame.setStyleSheet(f"""
            QFrame {{
                background: {get_theme_color('bg_panel')};
                border: 1px solid {get_theme_color('border_subtle')};
                border-radius: 8px;
            }}
        """)
        form_layout = QVBoxLayout(form_frame)
        form_layout.setContentsMargins(16, 16, 16, 16)
        form_layout.setSpacing(16)

        for label_text, placeholder, default, attr_name in [
            ("Session name", "e.g. Morning Shift", "PyQt Session", "name_input"),
            ("Operator", "e.g. john_doe", "local", "operator_input"),
        ]:
            field_layout = QVBoxLayout()
            field_layout.setSpacing(4)

            lbl = QLabel(label_text)
            lbl.setStyleSheet(
                f"font-size: {FontSize.CAPTION}px; font-weight: 600; "
                f"color: {get_theme_color('text_secondary')}; background: transparent;"
            )
            field_layout.addWidget(lbl)

            input_widget = LineEdit(self)
            input_widget.setText(default)
            input_widget.setPlaceholderText(placeholder)
            input_widget.setFixedHeight(36)
            input_widget.setStyleSheet(f"""
                LineEdit {{
                    background: {get_theme_color('bg_input')};
                    color: {get_theme_color('text_primary')};
                    border: 1px solid {get_theme_color('border_subtle')};
                    border-radius: 4px;
                    padding: 4px 8px;
                    font-family: {FONT_FAMILY};
                    font-size: {FontSize.BODY}px;
                }}
                LineEdit:focus {{
                    border: 1px solid {get_theme_color('border_focus')};
                }}
            """)
            setattr(self, attr_name, input_widget)
            field_layout.addWidget(input_widget)

            form_layout.addLayout(field_layout)

        layout.addWidget(form_frame)

        button_row = QHBoxLayout()
        button_row.addStretch(1)

        cancel_button = PushButton("Cancel", self)
        cancel_button.setFixedHeight(34)
        cancel_button.setStyleSheet(f"""
            PushButton {{
                background: {get_theme_color('bg_input')};
                color: {get_theme_color('text_primary')};
                border: 1px solid {get_theme_color('border_subtle')};
                border-radius: 4px;
                padding: 0 16px;
                font-size: {FontSize.BODY}px;
            }}
            PushButton:hover {{
                background: {get_theme_color('bg_panel_hover')};
            }}
        """)
        cancel_button.clicked.connect(self.reject)
        button_row.addWidget(cancel_button)

        start_button = PrimaryPushButton("Start Session", self)
        start_button.setFixedHeight(34)
        start_button.clicked.connect(self.accept)
        button_row.addWidget(start_button)

        layout.addLayout(button_row)

    def values(self) -> tuple[str, str]:
        return self.name_input.text().strip(), self.operator_input.text().strip()


class MainWindow(MSFluentWindow):
    def __init__(
        self,
        source: str = "realsense",
        api_url: str = "http://localhost:3000",
        parent=None,
    ):
        super().__init__(parent)
        self.setWindowTitle("Jetson Fastener Counter - PyFarm")
        self.setMinimumSize(1100, 780)

        self._source = source
        self._api_url = api_url.rstrip("/")
        self._dark_mode = True

        setTheme(Theme.DARK)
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
        self.history_page.delete_requested.connect(self._on_delete_session)
        self.settings_page.settings_changed.connect(self._on_settings_changed)

    def _build_navigation(self):
        self.addSubInterface(
            self.dashboard_page, _icon("HOME", FIF.SETTING), "Dashboard"
        )
        self.addSubInterface(
            self.live_page, _icon("PLAY", FIF.SETTING), "Live Count"
        )
        self.addSubInterface(
            self.history_page, _icon("HISTORY", FIF.SETTING), "History"
        )
        self.addSubInterface(
            self.tuning_page,
            _icon("SETTING", FIF.SETTING),
            "Engine Tuning",
        )
        self.addSubInterface(
            self.camera_page,
            _icon("VIDEO", FIF.SETTING),
            "Camera Setup",
        )
        self.addSubInterface(
            self.settings_page,
            _icon("SETTING", FIF.SETTING),
            "Settings",
        )

        self.navigationInterface.addItem(
            routeKey="theme-toggle",
            icon=_icon("BRUSH", FIF.SETTING),
            text="Theme",
            onClick=self._toggle_theme,
            selectable=False,
        )

        self.navigationInterface.setCurrentItem(self.dashboard_page.objectName())

    def _start_threads(self):
        self.controller = ApplicationController(self._source, self._api_url, self)
        self.controller.frame_changed.connect(self._on_frame_ready)
        self.controller.stats_changed.connect(self._on_stats_ready)
        self.controller.api_status_changed.connect(self._on_api_status)
        self.controller.session_failed.connect(self._on_session_error)
        self.controller.session_completed.connect(self._on_session_completed)
        self.controller.realtime_event.connect(self._on_realtime_event)
        self.controller.engine_config_changed.connect(self._on_engine_config_changed)
        self.controller.ws_connected.connect(self._on_ws_connected)
        self.controller.redis_connected.connect(self._on_redis_connected)
        self.controller.start()

    def _toggle_theme(self):
        self._dark_mode = not self._dark_mode
        setTheme(Theme.DARK if self._dark_mode else Theme.LIGHT)
        self._set_status("Dark mode enabled" if self._dark_mode else "Light mode enabled")

    def _set_status(self, message: str):
        self.setStatusTip(message)

    def _on_frame_ready(self, qimage: QImage):
        self.dashboard_page.on_frame(qimage)
        self.live_page.on_frame(qimage)

    def _on_stats_ready(self, stats: dict):
        if "error" in stats:
            self._set_status(f"Error: {stats['error']}")
            InfoBar.error(
                title="Pipeline error",
                content=stats["error"],
                orient=Qt.Orientation.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP_RIGHT,
                duration=5000,
                parent=self,
            )
            return

        self.dashboard_page.on_stats(stats)
        self.live_page.on_stats(stats)

        count = stats.get("count", 0)
        fps = stats.get("fps", 0)
        inference = stats.get("inference_ms", 0)
        camera = stats.get("camera_connected", False)
        redis = stats.get("redis_connected", False)
        session = stats.get("session_name", "")
        self._set_status(
            f"Count {count} | FPS {fps} | {inference}ms | "
            f"Camera {'on' if camera else 'off'} | Redis {'on' if redis else 'off'}"
            + (f" | {session}" if session else "")
        )

    def _on_api_status(self, data: dict):
        connected = data.get("api_connected", False)
        self.dashboard_page.set_api_status(connected)
        self.settings_page.set_connection_status(connected, connected, connected)

    def _on_ws_connected(self, connected: bool):
        self.dashboard_page.set_ws_status(connected)
        self.settings_page.ws_indicator.set_status(connected)

    def _on_redis_connected(self, connected: bool):
        self.dashboard_page.redis_status.set_connected(connected)
        self.settings_page.redis_indicator.set_status(connected)

    def _on_realtime_event(self, data: dict):
        event_type = data.get("type", "")
        if event_type == "count":
            session_id = data.get("sessionId", "")
            track_id = data.get("track_id", "")
            InfoBar.info(
                title="Count event",
                content=f"Track {track_id} counted in session {session_id[:8]}",
                orient=Qt.Orientation.Horizontal,
                isClosable=True,
                position=InfoBarPosition.BOTTOM_RIGHT,
                duration=2000,
                parent=self,
            )

    def _on_engine_config_changed(self, data: dict):
        section = data.get("section", "")
        InfoBar.info(
            title="Engine config updated",
            content=f"Section '{section}' updated via API. Reload pipeline to apply.",
            orient=Qt.Orientation.Horizontal,
            isClosable=True,
            position=InfoBarPosition.TOP_RIGHT,
            duration=4000,
            parent=self,
        )
        self.controller.reload_configuration()

    def _request_start_session(
        self, name: str = "PyQt Session", operator: str = "local"
    ):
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
            content=f"Creating {session_name}\u2026",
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
        InfoBar.success(
            title=title,
            content=content,
            orient=Qt.Orientation.Horizontal,
            isClosable=True,
            position=InfoBarPosition.TOP_RIGHT,
            duration=3000,
            parent=self,
        )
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
        InfoBar.error(
            title="Could not load history",
            content=message,
            orient=Qt.Orientation.Horizontal,
            isClosable=True,
            position=InfoBarPosition.TOP_RIGHT,
            duration=5000,
            parent=self,
        )

    def _on_delete_session(self, session_id: str):
        success = self.controller.delete_session(session_id)
        if success:
            InfoBar.success(
                title="Session deleted",
                content=f"Session {session_id[:8]}\u2026 removed.",
                orient=Qt.Orientation.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP_RIGHT,
                duration=3000,
                parent=self,
            )
            self._load_history()
        else:
            InfoBar.error(
                title="Delete failed",
                content=f"Could not delete session {session_id[:8]}\u2026",
                orient=Qt.Orientation.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP_RIGHT,
                duration=5000,
                parent=self,
            )

    def _on_settings_changed(self, settings: dict):
        new_api_url = settings.get("api_url", self._api_url)
        if new_api_url != self._api_url:
            self._api_url = new_api_url.rstrip("/")
            self.controller.update_api_url(self._api_url)

        InfoBar.success(
            title="Settings saved",
            content="Connection settings updated.",
            orient=Qt.Orientation.Horizontal,
            isClosable=True,
            position=InfoBarPosition.TOP_RIGHT,
            duration=3000,
            parent=self,
        )

    def closeEvent(self, event):
        self.controller.shutdown()
        event.accept()


FluentMainWindow = MainWindow
FluentWindow = MainWindow
