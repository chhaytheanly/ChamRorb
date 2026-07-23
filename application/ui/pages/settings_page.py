from PyQt6.QtCore import pyqtSignal, Qt, QSettings
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QScrollArea,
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
    CardWidget,
    Theme,
    setTheme,
    setThemeColor,
)

from application.ui.components import (
    ConnectionIndicator,
    FONT_FAMILY,
    FontSize,
    PageHeader,
    Spacing,
    get_theme_color,
)


def _section_label(text: str, parent=None, store=None) -> QLabel:
    lbl = QLabel(text, parent)
    if store is not None:
        store.append(("section", lbl))
    return lbl


def _separator(parent=None, store=None) -> QFrame:
    sep = QFrame(parent)
    sep.setFrameShape(QFrame.Shape.NoFrame)
    sep.setFixedHeight(1)
    if store is not None:
        store.append(("separator", sep))
    return sep


def _field_row(label_text: str, widget: QWidget, description: str = "", parent=None, store=None) -> QVBoxLayout:
    """Flat field row: label above input."""
    outer = QVBoxLayout()
    outer.setContentsMargins(0, 0, 0, 0)
    outer.setSpacing(Spacing.TIGHT)

    lbl = CaptionLabel(label_text, parent)
    if store is not None:
        store.append(("field_label", lbl))
    outer.addWidget(lbl)

    if description:
        desc = BodyLabel(description, parent)
        if store is not None:
            store.append(("field_desc", desc))
        desc.setWordWrap(True)
        outer.addWidget(desc)

    outer.addWidget(widget)
    return outer


class SettingsPage(QWidget):
    settings_changed = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._qsettings = QSettings("PyFarm", "JetsonCounter")
        self._theme_labels = []
        self._theme_separators = []
        self._build_ui()
        self._load_settings()
        self._apply_theme()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(Spacing.PAGE, Spacing.PAGE, Spacing.PAGE, Spacing.PAGE)
        root.setSpacing(0)

        root.addWidget(PageHeader(
            "Settings",
            "Configure API connection, Redis, appearance, and engine sync.",
        ))

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea { 
                border: none; 
                background: transparent; 
            }
            QScrollArea > QWidget > QWidget {
                background: transparent;
            }
        """)
        scroll.viewport().setStyleSheet("background: transparent;")

        scroll_content = QWidget()
        scroll_content.setStyleSheet("background: transparent;")
        body = QVBoxLayout(scroll_content)
        body.setContentsMargins(0, Spacing.SECTION, 0, 0)
        body.setSpacing(Spacing.SECTION)

        # ── Connection ────────────────────────────────────────────
        conn_card = CardWidget()
        conn_layout = QVBoxLayout(conn_card)
        conn_layout.setContentsMargins(18, 14, 18, 14)
        conn_layout.setSpacing(Spacing.FIELD)

        conn_layout.addWidget(_section_label("CONNECTION", store=self._theme_labels))

        self.api_url_input = LineEdit(conn_card)
        self.api_url_input.setText("http://localhost:3000")
        self.api_url_input.setPlaceholderText("http://localhost:3000")
        self.api_url_input.setFixedHeight(36)
        conn_layout.addLayout(_field_row("API URL", self.api_url_input, parent=conn_card, store=self._theme_labels))

        row_redis = QHBoxLayout()
        row_redis.setSpacing(12)

        self.redis_host_input = LineEdit(conn_card)
        self.redis_host_input.setText("localhost")
        self.redis_host_input.setPlaceholderText("localhost")
        self.redis_host_input.setFixedHeight(36)

        self.redis_port_input = SpinBox(conn_card)
        self.redis_port_input.setRange(1, 65535)
        self.redis_port_input.setValue(6379)
        self.redis_port_input.setFixedHeight(36)

        host_field = _field_row("Redis Host", self.redis_host_input, parent=conn_card, store=self._theme_labels)
        row_redis.addLayout(host_field)
        port_field = _field_row("Redis Port", self.redis_port_input, parent=conn_card, store=self._theme_labels)
        row_redis.addLayout(port_field)
        conn_layout.addLayout(row_redis)

        self.poll_interval_input = SpinBox(conn_card)
        self.poll_interval_input.setRange(1000, 30000)
        self.poll_interval_input.setValue(5000)
        self.poll_interval_input.setFixedHeight(36)
        conn_layout.addLayout(_field_row("Poll interval (ms)", self.poll_interval_input, parent=conn_card, store=self._theme_labels))

        status_row = QHBoxLayout()
        status_row.setSpacing(16)
        self.api_indicator = ConnectionIndicator("API", conn_card)
        self.ws_indicator = ConnectionIndicator("WebSocket", conn_card)
        self.redis_indicator = ConnectionIndicator("Redis", conn_card)
        status_row.addWidget(self.api_indicator)
        status_row.addWidget(self.ws_indicator)
        status_row.addWidget(self.redis_indicator)
        status_row.addStretch()
        conn_layout.addLayout(status_row)

        conn_layout.addSpacing(Spacing.TIGHT)

        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(0, 4, 0, 0)
        self.save_conn_button = PrimaryPushButton("Save connection", conn_card)
        self.save_conn_button.setFixedHeight(34)
        self.save_conn_button.clicked.connect(self._on_save_connection)
        btn_row.addWidget(self.save_conn_button)
        btn_row.addStretch()
        conn_layout.addLayout(btn_row)

        body.addWidget(conn_card)

        # ── Appearance ────────────────────────────────────────────
        appear_card = CardWidget()
        appear_layout = QVBoxLayout(appear_card)
        appear_layout.setContentsMargins(18, 14, 18, 14)
        appear_layout.setSpacing(Spacing.FIELD)

        appear_layout.addWidget(_section_label("APPEARANCE", store=self._theme_labels))

        self.theme_combo = ComboBox(appear_card)
        self.theme_combo.addItems(["Light", "Dark", "System"])
        self.theme_combo.setFixedHeight(36)
        self.theme_combo.currentTextChanged.connect(self._on_theme_changed)
        appear_layout.addLayout(_field_row("Theme", self.theme_combo, parent=appear_card, store=self._theme_labels))

        self.accent_input = LineEdit(appear_card)
        self.accent_input.setText("#2563EB")
        self.accent_input.setPlaceholderText("#2563EB")
        self.accent_input.setFixedHeight(36)
        self.accent_input.textChanged.connect(self._on_accent_changed)
        appear_layout.addLayout(_field_row("Accent color", self.accent_input, "Hex color code.", parent=appear_card, store=self._theme_labels))

        body.addWidget(appear_card)

        # ── Engine Sync ───────────────────────────────────────────
        sync_card = CardWidget()
        sync_layout = QVBoxLayout(sync_card)
        sync_layout.setContentsMargins(18, 14, 18, 14)
        sync_layout.setSpacing(Spacing.FIELD)

        sync_layout.addWidget(_section_label("ENGINE SYNC", store=self._theme_labels))

        sync_desc = BodyLabel(
            "Pull engine configuration from the Express.js API and apply locally.", sync_card
        )
        self._theme_labels.append(("text_secondary", sync_desc))
        sync_layout.addWidget(sync_desc)

        sync_btn_row = QHBoxLayout()
        sync_btn_row.setSpacing(10)
        self.pull_config_button = PushButton("Pull from API", sync_card)
        self.pull_config_button.setFixedHeight(34)
        self.pull_config_button.clicked.connect(self._on_pull_config)
        sync_btn_row.addWidget(self.pull_config_button)

        self.push_config_button = PushButton("Push to API", sync_card)
        self.push_config_button.setFixedHeight(34)
        self.push_config_button.clicked.connect(self._on_push_config)
        sync_btn_row.addWidget(self.push_config_button)
        sync_btn_row.addStretch()
        sync_layout.addLayout(sync_btn_row)

        body.addWidget(sync_card)

        # ── About ─────────────────────────────────────────────────
        about_card = CardWidget()
        about_layout = QVBoxLayout(about_card)
        about_layout.setContentsMargins(18, 14, 18, 14)
        about_layout.setSpacing(Spacing.FIELD)

        about_layout.addWidget(_section_label("ABOUT", store=self._theme_labels))

        version_lbl = BodyLabel("PyFarm Jetson Fastener Counter v1.0", about_card)
        self._theme_labels.append(("text_secondary", version_lbl))
        about_layout.addWidget(version_lbl)

        desc_lbl = CaptionLabel(
            "Desktop application powered by PyQt6 + qfluentwidgets.", about_card
        )
        self._theme_labels.append(("text_muted", desc_lbl))
        about_layout.addWidget(desc_lbl)

        body.addWidget(about_card)

        body.addStretch()
        scroll.setWidget(scroll_content)
        root.addWidget(scroll, 1)

        self.redis_port_input.setStyleSheet(
            f"SpinBox {{ background: {get_theme_color('bg_input')}; color: {get_theme_color('text_primary')}; "
            f"border: 1px solid {get_theme_color('border_subtle')}; border-radius: 4px; padding: 0 8px; "
            f"font-family: {FONT_FAMILY}; font-size: {FontSize.BODY}px; }}"
        )
        self.poll_interval_input.setStyleSheet(
            f"SpinBox {{ background: {get_theme_color('bg_input')}; color: {get_theme_color('text_primary')}; "
            f"border: 1px solid {get_theme_color('border_subtle')}; border-radius: 4px; padding: 0 8px; "
            f"font-family: {FONT_FAMILY}; font-size: {FontSize.BODY}px; }}"
        )

    def _apply_theme(self):
        for kind, widget in self._theme_labels:
            if kind == "section":
                widget.setStyleSheet(
                    f"color: {get_theme_color('text_accent')}; font-size: {FontSize.CAPTION}px; font-weight: 700; "
                    f"letter-spacing: 1px; text-transform: uppercase; padding-bottom: 4px; background: transparent;"
                )
            elif kind == "separator":
                widget.setStyleSheet(f"background: {get_theme_color('border_subtle')};")
            elif kind == "field_label":
                widget.setStyleSheet(f"color: {get_theme_color('text_secondary')}; font-weight: 600; background: transparent;")
            elif kind == "field_desc":
                widget.setStyleSheet(f"color: {get_theme_color('text_muted')}; font-size: {FontSize.CAPTION}px; background: transparent;")
            elif kind == "text_secondary":
                widget.setStyleSheet(f"color: {get_theme_color('text_secondary')}; background: transparent;")
            elif kind == "text_muted":
                widget.setStyleSheet(f"color: {get_theme_color('text_muted')}; background: transparent;")

        self.redis_port_input.setStyleSheet(
            f"SpinBox {{ background: {get_theme_color('bg_input')}; color: {get_theme_color('text_primary')}; "
            f"border: 1px solid {get_theme_color('border_subtle')}; border-radius: 4px; padding: 0 8px; "
            f"font-family: {FONT_FAMILY}; font-size: {FontSize.BODY}px; }}"
        )
        self.poll_interval_input.setStyleSheet(
            f"SpinBox {{ background: {get_theme_color('bg_input')}; color: {get_theme_color('text_primary')}; "
            f"border: 1px solid {get_theme_color('border_subtle')}; border-radius: 4px; padding: 0 8px; "
            f"font-family: {FONT_FAMILY}; font-size: {FontSize.BODY}px; }}"
        )

    def _load_settings(self):
        self.api_url_input.setText(self._qsettings.value("api_url", "http://localhost:3000"))
        self.redis_host_input.setText(self._qsettings.value("redis_host", "localhost"))
        self.redis_port_input.setValue(int(self._qsettings.value("redis_port", 6379)))
        self.poll_interval_input.setValue(int(self._qsettings.value("poll_interval", 5000)))
        saved_theme = self._qsettings.value("theme", "Dark")
        idx = self.theme_combo.findText(saved_theme)
        if idx >= 0:
            self.theme_combo.setCurrentIndex(idx)
        saved_accent = self._qsettings.value("accent_color", "#2563EB")
        self.accent_input.setText(saved_accent)

    def _on_theme_changed(self, text: str):
        theme_map = {"Light": Theme.LIGHT, "Dark": Theme.DARK, "System": Theme.DARK}
        setTheme(theme_map.get(text, Theme.DARK))
        self._qsettings.setValue("theme", text)

    def _on_accent_changed(self, text: str):
        if text.startswith("#") and len(text) == 7:
            try:
                int(text[1:], 16)
                setThemeColor(text)
                self._qsettings.setValue("accent_color", text)
            except ValueError:
                pass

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
        self._qsettings.setValue("api_url", settings["api_url"])
        self._qsettings.setValue("redis_host", settings["redis_host"])
        self._qsettings.setValue("redis_port", settings["redis_port"])
        self._qsettings.setValue("poll_interval", settings["poll_interval"])
        self.settings_changed.emit(settings)

    def _on_pull_config(self):
        from PyQt6.QtWidgets import QApplication
        QApplication.instance().setProperty("pending_pull_config", True)

    def _on_push_config(self):
        from PyQt6.QtWidgets import QApplication
        QApplication.instance().setProperty("pending_push_config", True)
