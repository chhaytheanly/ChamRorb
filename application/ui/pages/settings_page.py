from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)
from qfluentwidgets import (
    ComboBox,
    LineEdit,
    PrimaryPushButton,
    PushButton,
    SpinBox,
    StrongBodyLabel,
    BodyLabel,
    CaptionLabel,
)

from application.ui.components import ConnectionIndicator, PageHeader, get_theme_color


def _section_label(text: str, parent=None) -> QLabel:
    lbl = QLabel(text, parent)
    lbl.setStyleSheet(
        f"color: {get_theme_color('text_accent')}; font-size: 11px; font-weight: 700; "
        f"letter-spacing: 1px; text-transform: uppercase; padding-bottom: 4px;"
    )
    return lbl


def _separator(parent=None) -> QFrame:
    sep = QFrame(parent)
    sep.setFrameShape(QFrame.Shape.NoFrame)
    sep.setFixedHeight(1)
    sep.setStyleSheet(f"background: {get_theme_color('border_subtle')};")
    return sep


def _field_row(label_text: str, widget: QWidget, description: str = "", parent=None) -> QVBoxLayout:
    """Flat field row: label above input."""
    outer = QVBoxLayout()
    outer.setContentsMargins(0, 0, 0, 0)
    outer.setSpacing(4)

    lbl = CaptionLabel(label_text, parent)
    lbl.setStyleSheet(f"color: {get_theme_color('text_secondary')}; font-weight: 600;")
    outer.addWidget(lbl)

    if description:
        desc = BodyLabel(description, parent)
        desc.setStyleSheet(f"color: {get_theme_color('text_muted')}; font-size: 11px;")
        desc.setWordWrap(True)
        outer.addWidget(desc)

    outer.addWidget(widget)
    return outer


class SettingsPage(QWidget):
    settings_changed = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(0)

        root.addWidget(PageHeader(
            "Settings",
            "Configure API connection, Redis, appearance, and engine sync.",
        ))

        # Scrollable body
        scroll = QWidget()
        scroll.setStyleSheet("background: transparent;")
        body = QVBoxLayout(scroll)
        body.setContentsMargins(0, 16, 0, 0)
        body.setSpacing(0)

        # ── Connection ────────────────────────────────────────────
        body.addWidget(_section_label("CONNECTION"))

        self.api_url_input = LineEdit(scroll)
        self.api_url_input.setText("http://localhost:3000")
        self.api_url_input.setPlaceholderText("http://localhost:3000")
        self.api_url_input.setFixedHeight(36)
        body.addLayout(_field_row("API URL", self.api_url_input, parent=scroll))

        row_redis = QHBoxLayout()
        row_redis.setSpacing(12)

        self.redis_host_input = LineEdit(scroll)
        self.redis_host_input.setText("localhost")
        self.redis_host_input.setPlaceholderText("localhost")
        self.redis_host_input.setFixedHeight(36)

        self.redis_port_input = SpinBox(scroll)
        self.redis_port_input.setRange(1, 65535)
        self.redis_port_input.setValue(6379)
        self.redis_port_input.setFixedHeight(36)

        host_field = _field_row("Redis Host", self.redis_host_input, parent=scroll)
        row_redis.addLayout(host_field)
        port_field = _field_row("Redis Port", self.redis_port_input, parent=scroll)
        row_redis.addLayout(port_field)
        body.addLayout(row_redis)

        self.poll_interval_input = SpinBox(scroll)
        self.poll_interval_input.setRange(1000, 30000)
        self.poll_interval_input.setValue(5000)
        self.poll_interval_input.setFixedHeight(36)
        body.addLayout(_field_row("Poll interval (ms)", self.poll_interval_input, parent=scroll))

        # Status indicators
        status_row = QHBoxLayout()
        status_row.setSpacing(16)
        self.api_indicator = ConnectionIndicator("API", scroll)
        self.ws_indicator = ConnectionIndicator("WebSocket", scroll)
        self.redis_indicator = ConnectionIndicator("Redis", scroll)
        status_row.addWidget(self.api_indicator)
        status_row.addWidget(self.ws_indicator)
        status_row.addWidget(self.redis_indicator)
        status_row.addStretch()
        body.addLayout(status_row)

        body.addSpacing(6)

        # Save button
        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(0, 4, 0, 0)
        self.save_conn_button = PrimaryPushButton("Save connection", scroll)
        self.save_conn_button.setFixedHeight(34)
        self.save_conn_button.clicked.connect(self._on_save_connection)
        btn_row.addWidget(self.save_conn_button)
        btn_row.addStretch()
        body.addLayout(btn_row)

        body.addSpacing(8)
        body.addWidget(_separator(scroll))
        body.addSpacing(8)

        body.addWidget(_section_label("APPEARANCE"))

        self.theme_combo = ComboBox(scroll)
        self.theme_combo.addItems(["Light", "Dark", "System"])
        self.theme_combo.setFixedHeight(36)
        body.addLayout(_field_row("Theme", self.theme_combo, parent=scroll))

        self.accent_input = LineEdit(scroll)
        self.accent_input.setText("#2563EB")
        self.accent_input.setPlaceholderText("#2563EB")
        self.accent_input.setFixedHeight(36)
        body.addLayout(_field_row("Accent color", self.accent_input, "Hex color code.", parent=scroll))

        body.addSpacing(8)
        body.addWidget(_separator(scroll))
        body.addSpacing(8)

        body.addWidget(_section_label("ENGINE SYNC"))

        body.addWidget(
            BodyLabel(
                "Pull engine configuration from the Express.js API and apply locally.",
                scroll,
            )
        )

        sync_btn_row = QHBoxLayout()
        sync_btn_row.setSpacing(10)
        self.pull_config_button = PushButton("Pull from API", scroll)
        self.pull_config_button.setFixedHeight(34)
        self.pull_config_button.clicked.connect(self._on_pull_config)
        sync_btn_row.addWidget(self.pull_config_button)

        self.push_config_button = PushButton("Push to API", scroll)
        self.push_config_button.setFixedHeight(34)
        self.push_config_button.clicked.connect(self._on_push_config)
        sync_btn_row.addWidget(self.push_config_button)
        sync_btn_row.addStretch()
        body.addLayout(sync_btn_row)

        body.addSpacing(8)
        body.addWidget(_separator(scroll))
        body.addSpacing(8)

        body.addWidget(_section_label("ABOUT"))

        version_lbl = BodyLabel("PyFarm Jetson Fastener Counter v1.0", scroll)
        version_lbl.setStyleSheet(f"color: {get_theme_color('text_secondary')};")
        body.addWidget(version_lbl)

        desc_lbl = CaptionLabel(
            "Desktop application powered by PyQt6 + qfluentwidgets.", scroll
        )
        desc_lbl.setStyleSheet(f"color: {get_theme_color('text_muted')};")
        body.addWidget(desc_lbl)

        body.addStretch()

        root.addWidget(scroll, 1)

        self.redis_port_input.setStyleSheet(
            f"SpinBox {{ background: {get_theme_color('bg_input')}; color: {get_theme_color('text_primary')}; "
            f"border: 1px solid {get_theme_color('border_subtle')}; border-radius: 4px; padding: 0 8px; "
            f"font-family: 'JetBrains Mono', monospace; font-size: 13px; }}"
        )
        self.poll_interval_input.setStyleSheet(
            f"SpinBox {{ background: {get_theme_color('bg_input')}; color: {get_theme_color('text_primary')}; "
            f"border: 1px solid {get_theme_color('border_subtle')}; border-radius: 4px; padding: 0 8px; "
            f"font-family: 'JetBrains Mono', monospace; font-size: 13px; }}"
        )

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
