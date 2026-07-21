from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)
from qfluentwidgets import (
    BodyLabel,
    CardWidget,
    ComboBox,
    PrimaryPushButton,
    PushButton,
    StrongBodyLabel,
)

from application.ui.components import ConnectionIndicator, PageHeader


class SettingsPage(QWidget):
    settings_changed = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        layout.addWidget(
            PageHeader(
                "Settings",
                "Configure API connection, Redis, appearance, and engine sync.",
            )
        )

        conn_card = CardWidget(self)
        conn_layout = QVBoxLayout(conn_card)
        conn_layout.setContentsMargins(20, 18, 20, 18)
        conn_layout.setSpacing(12)

        conn_layout.addWidget(StrongBodyLabel("Connection", conn_card))

        form = QFormLayout()
        form.setLabelAlignment(
            __import__("PyQt6.QtCore", fromlist=["Qt"]).Qt.AlignmentFlag.AlignRight
        )
        form.setHorizontalSpacing(14)
        form.setVerticalSpacing(10)

        self.api_url_input = QLineEdit(conn_card)
        self.api_url_input.setText("http://localhost:3000")
        self.api_url_input.setPlaceholderText("http://localhost:3000")
        form.addRow("API URL", self.api_url_input)

        self.redis_host_input = QLineEdit(conn_card)
        self.redis_host_input.setText("localhost")
        form.addRow("Redis host", self.redis_host_input)

        self.redis_port_input = QSpinBox(conn_card)
        self.redis_port_input.setRange(1, 65535)
        self.redis_port_input.setValue(6379)
        form.addRow("Redis port", self.redis_port_input)

        self.poll_interval_input = QSpinBox(conn_card)
        self.poll_interval_input.setRange(1000, 30000)
        self.poll_interval_input.setValue(5000)
        self.poll_interval_input.setSuffix(" ms")
        form.addRow("Poll interval", self.poll_interval_input)

        conn_layout.addLayout(form)

        status_row = QHBoxLayout()
        self.api_indicator = ConnectionIndicator("API", conn_card)
        self.ws_indicator = ConnectionIndicator("WebSocket", conn_card)
        self.redis_indicator = ConnectionIndicator("Redis", conn_card)
        status_row.addWidget(self.api_indicator)
        status_row.addWidget(self.ws_indicator)
        status_row.addWidget(self.redis_indicator)
        status_row.addStretch()
        conn_layout.addLayout(status_row)

        btn_row = QHBoxLayout()
        self.save_conn_button = PrimaryPushButton("Save connection")
        self.save_conn_button.clicked.connect(self._on_save_connection)
        btn_row.addWidget(self.save_conn_button)
        btn_row.addStretch()
        conn_layout.addLayout(btn_row)

        layout.addWidget(conn_card)

        theme_card = CardWidget(self)
        theme_layout = QVBoxLayout(theme_card)
        theme_layout.setContentsMargins(20, 18, 20, 18)
        theme_layout.setSpacing(12)
        theme_layout.addWidget(StrongBodyLabel("Appearance", theme_card))

        theme_form = QFormLayout()
        theme_form.setLabelAlignment(
            __import__("PyQt6.QtCore", fromlist=["Qt"]).Qt.AlignmentFlag.AlignRight
        )
        theme_form.setHorizontalSpacing(14)

        self.theme_combo = ComboBox(theme_card)
        self.theme_combo.addItems(["Light", "Dark", "System"])
        theme_form.addRow("Theme", self.theme_combo)

        self.accent_input = QLineEdit(theme_card)
        self.accent_input.setText("#2563eb")
        self.accent_input.setPlaceholderText("#2563eb")
        theme_form.addRow("Accent color", self.accent_input)

        theme_layout.addLayout(theme_form)
        layout.addWidget(theme_card)

        sync_card = CardWidget(self)
        sync_layout = QVBoxLayout(sync_card)
        sync_layout.setContentsMargins(20, 18, 20, 18)
        sync_layout.setSpacing(12)
        sync_layout.addWidget(StrongBodyLabel("Engine sync", sync_card))
        sync_layout.addWidget(
            BodyLabel(
                "Pull engine configuration from the Express.js API and apply locally.",
                sync_card,
            )
        )

        sync_btn_row = QHBoxLayout()
        self.pull_config_button = PushButton("Pull from API")
        self.pull_config_button.clicked.connect(self._on_pull_config)
        sync_btn_row.addWidget(self.pull_config_button)

        self.push_config_button = PushButton("Push to API")
        self.push_config_button.clicked.connect(self._on_push_config)
        sync_btn_row.addWidget(self.push_config_button)
        sync_btn_row.addStretch()
        sync_layout.addLayout(sync_btn_row)
        layout.addWidget(sync_card)

        about_card = CardWidget(self)
        about_layout = QVBoxLayout(about_card)
        about_layout.setContentsMargins(20, 18, 20, 18)
        about_layout.setSpacing(8)
        about_layout.addWidget(StrongBodyLabel("About", about_card))
        about_layout.addWidget(BodyLabel("PyFarm Jetson Fastener Counter v1.0", about_card))
        about_layout.addWidget(
            BodyLabel(
                "Desktop application powered by PyQt6 + qfluentwidgets.",
                about_card,
            )
        )
        layout.addWidget(about_card)
        layout.addStretch()

    def set_connection_status(self, api: bool, ws: bool, redis: bool):
        self.api_indicator.set_status(api)
        self.ws_indicator.set_status(ws)
        self.redis_indicator.set_status(redis)

    def get_api_url(self) -> str:
        return self.api_url_input.text().strip() or "http://localhost:3000"

    def get_redis_host(self) -> str:
        return self.redis_host_input.text().strip() or "localhost"

    def get_redis_port(self) -> int:
        return self.redis_port_input.value()

    def get_poll_interval(self) -> int:
        return self.poll_interval_input.value()

    def _on_save_connection(self):
        settings = {
            "api_url": self.get_api_url(),
            "redis_host": self.get_redis_host(),
            "redis_port": self.get_redis_port(),
            "poll_interval": self.get_poll_interval(),
        }
        self.settings_changed.emit(settings)

    def _on_pull_config(self):
        from PyQt6.QtWidgets import QApplication

        QApplication.instance().setProperty("pending_pull_config", True)

    def _on_push_config(self):
        from PyQt6.QtWidgets import QApplication

        QApplication.instance().setProperty("pending_push_config", True)
