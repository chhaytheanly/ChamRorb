from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout, QTableWidgetItem, QVBoxLayout, QWidget
from qfluentwidgets import CardWidget, PrimaryPushButton, TableWidget

from application.ui.components import PageHeader


class HistoryPage(QWidget):
    refresh_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)
        header = QHBoxLayout(); header.addWidget(PageHeader("Session history", "Review completed and active sessions from the existing API.")); header.addStretch()
        self.refresh_button = PrimaryPushButton("Refresh", self)
        self.refresh_button.clicked.connect(self.refresh_requested)
        header.addWidget(self.refresh_button)
        layout.addLayout(header)
        card = CardWidget(self)
        card_layout = QVBoxLayout(card); card_layout.setContentsMargins(12, 12, 12, 12)
        self.table = TableWidget(self)
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Session", "Started", "Operator", "Count", "Status"])
        self.table.setEditTriggers(TableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(TableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().hide()
        self.table.horizontalHeader().setStretchLastSection(True)
        card_layout.addWidget(self.table)
        layout.addWidget(card, 1)

    def set_loading(self, loading: bool):
        self.refresh_button.setEnabled(not loading)
        self.refresh_button.setText("Refreshing…" if loading else "Refresh")

    def set_sessions(self, sessions: list):
        self.table.setRowCount(0)
        for row, session in enumerate(sessions):
            self.table.insertRow(row)
            values = [
                session.get("name", "—"),
                session.get("startTime", "—"),
                session.get("operator", "—"),
                session.get("totalCount", 0),
                session.get("status", "—"),
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | (Qt.AlignmentFlag.AlignRight if column == 3 else Qt.AlignmentFlag.AlignLeft))
                self.table.setItem(row, column, item)
