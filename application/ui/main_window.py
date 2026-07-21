from PyQt6.QtGui import QImage
from PyQt6.QtWidgets import QApplication, QHBoxLayout, QMainWindow, QStackedWidget, QVBoxLayout, QWidget

from application.ui.pages.dashboard_page import DashboardPage
from application.ui.pages.live_page import LiveCountPage
from application.ui.pages.history_page import HistoryPage
from application.ui.pages.tuning_page import TuningPage
from application.ui.pages.camera_page import CameraPage
from application.ui.pages.settings_page import SettingsPage
from application.ui.theme import ThemeManager
from application.ui.widgets.sidebar import Sidebar
from application.ui.widgets.topbar import TopBar
from application.workers.vision_thread import VisionThread
from application.workers.api_thread import ApiPollThread


PAGE_MAP = {
    "dashboard": 0,
    "live": 1,
    "history": 2,
    "tuning": 3,
    "camera": 4,
    "settings": 5,
}


class MainWindow(QMainWindow):
    def __init__(self, source: str = "realsense", api_url: str = "http://localhost:3000"):
        super().__init__()
        self.setWindowTitle("Jetson Fastener Counter - PyFarm")
        self.setMinimumSize(1280, 800)

        self._session_pending = False

        self._build_layout()

        self.vision_thread = VisionThread(source=source, api_url=api_url)
        self.vision_thread.frame_ready.connect(self._on_frame_ready)
        self.vision_thread.stats_ready.connect(self._on_stats_ready)
        self.vision_thread.session_error.connect(self._on_session_error)
        self.vision_thread.start()

        self.api_thread = ApiPollThread(api_url=api_url, interval_ms=5000)
        self.api_thread.status_ready.connect(self._on_api_status)
        self.api_thread.start()

    def _build_layout(self):
        central = QWidget()
        self.setCentralWidget(central)

        outer = QVBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self.topbar = TopBar()
        self.topbar.theme_toggled.connect(self._on_theme_toggled)
        outer.addWidget(self.topbar)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.page_changed.connect(self._on_page_changed)
        body.addWidget(self.sidebar)

        content_bg = QWidget()
        content_bg.setStyleSheet(f"background-color: {ThemeManager.surface()};")
        content_layout = QVBoxLayout(content_bg)
        content_layout.setContentsMargins(24, 24, 24, 24)

        self.stack = QStackedWidget()
        self._pages = {}

        pages_data = [
            ("dashboard", DashboardPage),
            ("live", LiveCountPage),
            ("history", HistoryPage),
            ("tuning", TuningPage),
            ("camera", CameraPage),
            ("settings", SettingsPage),
        ]

        for key, page_class in pages_data:
            page = page_class()
            if isinstance(page, DashboardPage):
                page.set_start_callback(self._request_start_session)
                page.set_stop_callback(self._request_stop_session)
            if hasattr(page, "config_saved"):
                page.config_saved.connect(self._on_config_saved)
            self._pages[key] = page
            self.stack.addWidget(page)

        content_layout.addWidget(self.stack)
        body.addWidget(content_bg, 1)

        outer.addLayout(body, 1)

        ThemeManager.apply_theme(QApplication.instance(), dark=False)

    def _on_page_changed(self, key: str):
        idx = PAGE_MAP.get(key, 0)
        self.stack.setCurrentIndex(idx)

    def _on_theme_toggled(self, dark: bool):
        ThemeManager.apply_theme(QApplication.instance(), dark=dark)
        self.topbar.setStyleSheet(
            f"QFrame#topbar {{ background-color: {ThemeManager.card_bg()}; border-bottom: 1px solid {ThemeManager.card_border()}; min-height: 56px; max-height: 56px; }}"
        )
        self.sidebar.setStyleSheet(
            f"QFrame#sidebar {{ background-color: {ThemeManager.sidebar_bg()}; border-right: 1px solid {ThemeManager.card_border()}; min-width: 220px; max-width: 220px; }}"
        )

    def _on_frame_ready(self, qimage: QImage):
        if "dashboard" in self._pages:
            self._pages["dashboard"].on_frame(qimage)
        if "live" in self._pages:
            self._pages["live"].on_frame(qimage)

    def _on_stats_ready(self, stats: dict):
        if "error" in stats:
            self.statusBar().showMessage(f"Error: {stats['error']}")
            return

        if "dashboard" in self._pages:
            self._pages["dashboard"].on_stats(stats)
        if "live" in self._pages:
            self._pages["live"].on_stats(stats)

        cam_connected = stats.get("camera_connected", False)
        self.topbar.update_camera_status(cam_connected)

    def _on_api_status(self, data: dict):
        api_connected = data.get("api_connected", False)
        self.topbar.update_api_status(api_connected)

    def _request_start_session(self, name: str = "PyQt Session", operator: str = "local"):
        self._session_pending = True
        self.vision_thread.request_start_session(name, operator)

    def _request_stop_session(self):
        self._session_pending = False
        self.vision_thread.request_stop_session()

    def _on_config_saved(self, path: str):
        self.vision_thread.request_config_reload()

    def _on_session_error(self, message: str):
        self._session_pending = False

    def closeEvent(self, event):
        self.vision_thread.stop()
        self.api_thread.stop()
        event.accept()
