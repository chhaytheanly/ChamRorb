from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget

from application.ui.theme import ThemeManager


class SettingsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        header = QLabel("Settings")
        header.setStyleSheet(
            f"font-size: 20px; font-weight: 700; color: {ThemeManager.text_primary()};"
        )
        layout.addWidget(header)

        desc = QLabel("Application preferences and system configuration.")
        desc.setStyleSheet(f"font-size: 12px; color: {ThemeManager.text_muted()};")
        layout.addWidget(desc)

        layout.addStretch()
