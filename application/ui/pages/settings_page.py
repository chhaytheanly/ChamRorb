from PyQt6.QtWidgets import QVBoxLayout, QWidget
from qfluentwidgets import BodyLabel, CardWidget, StrongBodyLabel

from application.ui.components import PageHeader


class SettingsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24); layout.setSpacing(20)
        layout.addWidget(PageHeader("Settings", "Application preferences and deployment details."))
        card = CardWidget(self); card_layout = QVBoxLayout(card); card_layout.setContentsMargins(20, 18, 20, 18)
        card_layout.addWidget(StrongBodyLabel("System-managed preferences", card))
        card_layout.addWidget(BodyLabel("Theme is controlled from the navigation footer. Camera and engine options are available in their dedicated sections.", card))
        layout.addWidget(card); layout.addStretch()
