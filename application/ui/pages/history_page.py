from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget, QTableWidget, QTableWidgetItem, QHeaderView

from application.ui.theme import ThemeManager


class HistoryPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        header = QLabel("Session History")
        header.setStyleSheet(
            f"font-size: 20px; font-weight: 700; color: {ThemeManager.text_primary()};"
        )
        layout.addWidget(header)

        desc = QLabel("Browse past counting sessions and export data.")
        desc.setStyleSheet(f"font-size: 12px; color: {ThemeManager.text_muted()};")
        layout.addWidget(desc)

        table = QTableWidget(0, 5)
        table.setHorizontalHeaderLabels(["Session", "Date", "Operator", "Count", "Status"])
        table.horizontalHeader().setStretchLastSection(True)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {ThemeManager.card_bg()};
                border: 1px solid {ThemeManager.card_border()};
                border-radius: 8px;
                gridline-color: {ThemeManager.card_border()};
            }}
            QHeaderView::section {{
                background-color: {ThemeManager.surface()};
                color: {ThemeManager.text_muted()};
                font-weight: 600;
                font-size: 11px;
                padding: 8px;
                border: none;
                border-bottom: 1px solid {ThemeManager.card_border()};
            }}
        """)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setAlternatingRowColors(True)
        layout.addWidget(table)
