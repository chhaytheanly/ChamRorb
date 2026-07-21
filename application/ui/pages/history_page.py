from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QMessageBox,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from qfluentwidgets import CardWidget, PrimaryPushButton, PushButton, TableWidget

from application.ui.components import PageHeader


class HistoryPage(QWidget):
    refresh_requested = pyqtSignal()
    delete_requested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._sessions = []
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        header = QHBoxLayout()
        header.addWidget(
            PageHeader(
                "Session history",
                "Review completed and active sessions from the Express.js API.",
            )
        )
        header.addStretch()

        self.refresh_button = PrimaryPushButton("Refresh", self)
        self.refresh_button.clicked.connect(self.refresh_requested)
        header.addWidget(self.refresh_button)

        self.delete_button = PushButton("Delete selected", self)
        self.delete_button.setEnabled(False)
        self.delete_button.clicked.connect(self._on_delete_clicked)
        header.addWidget(self.delete_button)

        layout.addLayout(header)

        card = CardWidget(self)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(12, 12, 12, 12)

        self.table = TableWidget(self)
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Session", "Started", "Operator", "Count", "Status"]
        )
        self.table.setEditTriggers(TableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(TableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().hide()
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setColumnWidth(0, 80)
        self.table.setColumnWidth(1, 160)
        self.table.setColumnWidth(2, 160)
        self.table.setColumnWidth(3, 100)
        self.table.setColumnWidth(4, 80)
        self.table.selectionModel().selectionChanged.connect(self._on_selection_changed)
        card_layout.addWidget(self.table)
        layout.addWidget(card, 1)

    def set_loading(self, loading: bool):
        self.refresh_button.setEnabled(not loading)
        self.refresh_button.setText("Refreshing\u2026" if loading else "Refresh")

    def set_sessions(self, sessions: list):
        self._sessions = sessions
        self.table.setRowCount(0)
        for row, session in enumerate(sessions):
            self.table.insertRow(row)
            raw_id = session.get("id", "\u2014")
            short_id = raw_id[:8] + "\u2026" if len(raw_id) > 8 else raw_id
            start_time = session.get("startTime", "\u2014")
            if start_time and "T" in start_time:
                start_time = start_time.replace("T", " ")[:19]
            values = [
                short_id,
                session.get("name", "\u2014"),
                start_time,
                session.get("operator", "\u2014"),
                str(session.get("totalCount", 0)),
                session.get("status", "\u2014"),
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignVCenter
                    | (
                        Qt.AlignmentFlag.AlignRight
                        if column == 4
                        else Qt.AlignmentFlag.AlignLeft
                    )
                )
                item.setData(Qt.ItemDataRole.UserRole, raw_id)
                self.table.setItem(row, column, item)

    def _on_selection_changed(self):
        rows = self.table.selectionModel().selectedRows()
        self.delete_button.setEnabled(len(rows) > 0)

    def _on_delete_clicked(self):
        rows = self.table.selectionModel().selectedRows()
        if not rows:
            return
        row = rows[0].row()
        item = self.table.item(row, 0)
        if item:
            session_id = item.data(Qt.ItemDataRole.UserRole)
            reply = QMessageBox.question(
                self,
                "Delete session",
                f"Delete session {session_id[:8]}?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.delete_requested.emit(session_id)
