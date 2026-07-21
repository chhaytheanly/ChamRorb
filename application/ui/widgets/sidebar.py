from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QFrame, QLabel, QListWidget, QListWidgetItem, QVBoxLayout

from application.ui.style import sidebar_css


NAV_ITEMS = [
    ("Dashboard", "dashboard", True),
    ("Live Count", "live", False),
    ("History", "history", False),
    ("Engine Tuning", "tuning", False),
    ("Camera Setup", "camera", False),
    ("Settings", "settings", False),
]

SECTION_BREAKS = {"History", "Engine Tuning"}


class Sidebar(QFrame):
    page_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setStyleSheet(sidebar_css())
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        title = QLabel("PyFarm")
        title.setObjectName("sidebar-title")
        layout.addWidget(title)

        subtitle = QLabel("Fastener Counter")
        subtitle.setObjectName("sidebar-subtitle")
        layout.addWidget(subtitle)

        self._nav = QListWidget()
        self._nav.setObjectName("nav-list")
        self._nav.setFrameShape(QFrame.Shape.NoFrame)

        for label, key, is_main in NAV_ITEMS:
            item = QListWidgetItem(label)
            item.setData(256, key)
            self._nav.addItem(item)

        self._nav.setCurrentRow(0)
        self._nav.currentRowChanged.connect(self._on_row_changed)
        layout.addWidget(self._nav, 1)

    def _on_row_changed(self, row: int):
        if 0 <= row < len(NAV_ITEMS):
            key = NAV_ITEMS[row][1]
            self.page_changed.emit(key)

    def select_by_key(self, key: str):
        for i, (_, k, _) in enumerate(NAV_ITEMS):
            if k == key:
                self._nav.setCurrentRow(i)
                break

    @property
    def current_key(self) -> str:
        row = self._nav.currentRow()
        if 0 <= row < len(NAV_ITEMS):
            return NAV_ITEMS[row][1]
        return "dashboard"
