from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QFrame,
)
from qfluentwidgets import PrimaryPushButton, PushButton, TableWidget

from application.ui.components import FONT_FAMILY, FontSize, PageHeader, Spacing, get_theme_color


class StatusBadge(QWidget):
    """Small inline status badge for table cells."""
    _LABELS = {
        "completed": "Completed",
        "active": "Active",
        "running": "Running",
        "error": "Error",
        "stopped": "Stopped",
    }

    def __init__(self, status: str, parent=None):
        super().__init__(parent)
        label_text = self._LABELS.get(status.lower(), status.title())
        key = status.lower()
        if key in ("active", "running"):
            color = get_theme_color("accent")
        elif key == "completed":
            color = get_theme_color("success")
        elif key in ("error", "stopped"):
            color = get_theme_color("danger")
        else:
            color = get_theme_color("text_muted")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 3, 8, 3)
        layout.setSpacing(0)

        lbl = QLabel(label_text, self)
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet(
            f"color: {color}; font-size: {FontSize.CAPTION}px; font-weight: 600; background: transparent;"
        )
        layout.addWidget(lbl)

        self.setStyleSheet(
            f"background: {get_theme_color('bg_input')}; border-radius: 10px;"
        )
        self.setFixedHeight(22)
        self.setMinimumWidth(80)


class HistoryPage(QWidget):
    refresh_requested = pyqtSignal()
    delete_requested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._sessions = []
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(Spacing.PAGE, Spacing.PAGE, Spacing.PAGE, Spacing.PAGE)
        root.setSpacing(0)

        # Header row with buttons inline
        header_row = QHBoxLayout()
        header_row.setSpacing(12)
        header_row.addWidget(PageHeader(
            "Session History",
            "Review completed and active sessions from the Express.js API.",
        ))
        header_row.addStretch()

        self.refresh_button = PrimaryPushButton("Refresh", self)
        self.refresh_button.setFixedHeight(34)
        self.refresh_button.clicked.connect(self.refresh_requested)
        header_row.addWidget(self.refresh_button)

        self.delete_button = PushButton("Delete selected", self)
        self.delete_button.setFixedHeight(34)
        self.delete_button.setEnabled(False)
        self.delete_button.clicked.connect(self._on_delete_clicked)
        header_row.addWidget(self.delete_button)

        root.addLayout(header_row)

        root.addSpacing(12)

        # Flat table (no CardWidget wrapper)
        self.table = TableWidget(self)
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Session", "Started", "Operator", "Count", "Status"]
        )
        self.table.setEditTriggers(TableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(TableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().hide()
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setColumnWidth(0, 100)
        self.table.setColumnWidth(1, 180)
        self.table.setColumnWidth(2, 180)
        self.table.setColumnWidth(3, 120)
        self.table.setColumnWidth(4, 80)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(True)

        self.table.selectionModel().selectionChanged.connect(self._on_selection_changed)
        root.addWidget(self.table, 1)

        self._apply_theme()

    def _apply_theme(self):
        self.table.setStyleSheet(f"""
            TableWidget {{
                background: {get_theme_color('bg_panel')};
                border: 1px solid {get_theme_color('border_subtle')};
                border-radius: 6px;
                gridline-color: transparent;
                selection-background-color: {get_theme_color('accent_muted')};
                font-family: {FONT_FAMILY};
                font-size: {FontSize.BODY - 1}px;
            }}
            TableWidget::item {{
                padding: 6px 12px;
                border-bottom: 1px solid {get_theme_color('border_subtle')};
                color: {get_theme_color('text_primary')};
            }}
            TableWidget::item:selected {{
                background: {get_theme_color('accent_muted')};
                color: {get_theme_color('text_primary')};
            }}
            QHeaderView::section {{
                background: {get_theme_color('bg_surface')};
                color: {get_theme_color('text_secondary')};
                font-family: {FONT_FAMILY};
                font-size: {FontSize.CAPTION}px;
                font-weight: 700;
                letter-spacing: 0.5px;
                text-transform: uppercase;
                border: none;
                border-bottom: 1px solid {get_theme_color('border_subtle')};
                padding: 8px 12px;
                text-align: left;
            }}
            QTableCornerButton::section {{
                background: {get_theme_color('bg_surface')};
                border: none;
                border-bottom: 1px solid {get_theme_color('border_subtle')};
                border-right: 1px solid {get_theme_color('border_subtle')};
            }}
            QScrollBar:vertical {{
                background: transparent;
                width: 8px;
            }}
            QScrollBar::handle:vertical {{
                background: {get_theme_color('border_subtle')};
                border-radius: 4px;
                min-height: 30px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0;
            }}
        """)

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
                "",  # Status handled separately via widget
            ]
            for column, value in enumerate(values):
                if column == 5:
                    # Status column — use badge widget
                    status = session.get("status", "\u2014")
                    badge = StatusBadge(status, self.table)
                    self.table.setCellWidget(row, column, badge)
                else:
                    item = QTableWidgetItem(value)
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignVCenter
                        | (
                            Qt.AlignmentFlag.AlignRight
                            if column == 4
                            else Qt.AlignmentFlag.AlignLeft
                        )
                    )
                    # Monospace for IDs and counts
                    if column in (0, 4):
                        item.setFont(self.table.font())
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
