from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QWidget

from application.ui.style import topbar_css, status_dot_css
from application.ui.theme import ThemeManager


class StatusBadge(QWidget):
    def __init__(self, label: str, parent=None):
        super().__init__(parent)
        self._label_text = label
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 4, 12, 4)
        layout.setSpacing(6)

        self._dot = QLabel()
        layout.addWidget(self._dot)

        self._label = QLabel(label)
        self._label.setStyleSheet("font-size: 11px; font-weight: 500;")
        layout.addWidget(self._label)

        self.set_connected(False)

    def set_connected(self, connected: bool):
        color = ThemeManager.success() if connected else ThemeManager.danger()
        text_color = color
        bg = f"{color}15" if connected else f"{color}15"
        self._dot.setStyleSheet(status_dot_css(color))
        self._label.setText(f"{self._label_text} {'Connected' if connected else 'Disconnected'}")
        self._label.setStyleSheet(f"font-size: 11px; font-weight: 500; color: {text_color};")
        self.setStyleSheet(
            f"background-color: {bg}; border: 1px solid {color}40; border-radius: 9999px;"
        )


class TopBar(QFrame):
    theme_toggled = pyqtSignal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("topbar")
        self.setStyleSheet(topbar_css())
        self._dark_mode = False
        self._build()

    def _build(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 0, 24, 0)

        title = QLabel("Jetson Fastener Counter")
        title.setObjectName("topbar-title")
        layout.addWidget(title)

        layout.addStretch()

        self._camera_badge = StatusBadge("Camera")
        layout.addWidget(self._camera_badge)
        layout.addSpacing(8)

        self._api_badge = StatusBadge("API")
        layout.addWidget(self._api_badge)
        layout.addSpacing(8)

        self._theme_btn = QPushButton("🌙" if not self._dark_mode else "☀️")
        self._theme_btn.setFixedSize(36, 36)
        self._theme_btn.setStyleSheet(
            "QPushButton { background: transparent; border: 1px solid %s; border-radius: 18px; font-size: 16px; }"
            % ThemeManager.card_border()
        )
        self._theme_btn.clicked.connect(self._toggle_theme)
        layout.addWidget(self._theme_btn)

    def _toggle_theme(self):
        dark = ThemeManager.toggle()
        self._dark_mode = dark
        self._theme_btn.setText("☀️" if dark else "🌙")
        self.theme_toggled.emit(dark)

    def update_camera_status(self, connected: bool):
        self._camera_badge.set_connected(connected)

    def update_api_status(self, connected: bool):
        self._api_badge.set_connected(connected)
