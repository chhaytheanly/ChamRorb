from typing import Tuple

from pydantic import BaseModel
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from application.ui.config_editor.config_manager import ConfigManager
from application.ui.config_editor.field_factory import make_nested_form
from application.ui.theme import ThemeManager
from application.ui.style import primary_btn_css, outline_btn_css, destructive_btn_css


class DynamicConfigPage(QWidget):
    """
    Reads a Pydantic model + ConfigManager, renders the form dynamically,
    and writes back to YAML on save. No field definitions are hardcoded here.
    """

    def __init__(
        self,
        title: str,
        description: str,
        config_manager: ConfigManager,
        parent=None,
    ):
        super().__init__(parent)
        self._config_manager = config_manager
        self._title = title
        self._description = description
        self._getters = None
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        header = QLabel(self._title)
        header.setStyleSheet(
            f"font-size: 20px; font-weight: 700; color: {ThemeManager.text_primary()};"
        )
        layout.addWidget(header)

        desc = QLabel(self._description)
        desc.setStyleSheet(
            f"font-size: 12px; color: {ThemeManager.text_muted()};"
        )
        desc.setWordWrap(True)
        layout.addWidget(desc)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        self._form_container = QWidget()
        self._form_container.setStyleSheet("background: transparent;")
        self._form_layout = QVBoxLayout(self._form_container)
        self._form_layout.setContentsMargins(0, 0, 0, 0)
        self._form_layout.setSpacing(12)

        scroll.setWidget(self._form_container)
        layout.addWidget(scroll, 1)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        self._save_btn = QPushButton("Save Changes")
        self._save_btn.setStyleSheet(primary_btn_css())
        self._save_btn.clicked.connect(self._save)
        btn_row.addWidget(self._save_btn)

        self._reset_btn = QPushButton("Reset to File")
        self._reset_btn.setStyleSheet(outline_btn_css())
        self._reset_btn.clicked.connect(self._reload)
        btn_row.addWidget(self._reset_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        self._reload()

    def _reload(self):
        for i in reversed(range(self._form_layout.count())):
            item = self._form_layout.itemAt(i)
            if item and item.widget():
                item.widget().deleteLater()

        instance = self._config_manager.load()
        widget, collect_values = make_nested_form(instance)
        self._collect_values = collect_values
        self._form_layout.addWidget(widget)

    def _save(self):
        if self._collect_values is None:
            return

        raw = self._collect_values()
        current = self._config_manager.current
        if current is None:
            return

        updated = current.model_copy(update=raw)
        self._config_manager.save(updated)
