from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
    QScrollArea,
    QFrame,
)

from qfluentwidgets import PrimaryPushButton, PushButton, InfoBar, InfoBarPosition

from application.ui.config_editor.config_manager import ConfigManager
from application.ui.config_editor.field_factory import make_nested_form
from application.ui.components import get_theme_color, PageHeader  # Reuse your existing component!


class DynamicConfigPage(QWidget):

    def __init__(
        self,
        title: str,
        description: str,
        config_manager: ConfigManager,
        show_header: bool = True,
        parent=None,
    ):
        super().__init__(parent)
        self._config_manager = config_manager
        self._title = title
        self._description = description
        self._show_header = show_header
        self._collect_values = None
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        if self._show_header:
            header = PageHeader(self._title, self._description)
            layout.addWidget(header)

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

            self._form_container = QWidget()
            self._form_container.setStyleSheet("background: transparent;")
            
            self._form_layout = QVBoxLayout(self._form_container)
            self._form_layout.setContentsMargins(16, 8, 16, 16)
            self._form_layout.setSpacing(16)

            scroll.setWidget(self._form_container)
            layout.addWidget(scroll, 1)
        else:
            self._form_container = QWidget()
            self._form_container.setStyleSheet("background: transparent;")
            
            self._form_layout = QVBoxLayout(self._form_container)
            self._form_layout.setContentsMargins(0, 4, 0, 4)
            self._form_layout.setSpacing(12)

            layout.addWidget(self._form_container, 1)

        btn_separator = QFrame()
        btn_separator.setFrameShape(QFrame.Shape.HLine)  
        btn_separator.setFrameShadow(QFrame.Shadow.Plain)
        btn_separator.setStyleSheet(f"background: {get_theme_color('border_subtle')}; border: none; max-height: 1px;")
        layout.addWidget(btn_separator)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)
        btn_row.setContentsMargins(16, 8, 16, 12)

        self._save_btn = PrimaryPushButton("Save Changes")
        self._save_btn.setFixedHeight(36)
        self._save_btn.clicked.connect(self._save)
        btn_row.addWidget(self._save_btn)

        self._reset_btn = PushButton("Reset to Defaults")
        self._reset_btn.setFixedHeight(36)
        self._reset_btn.setToolTip("Discard unsaved changes and reload from file")
        self._reset_btn.clicked.connect(self._reload)
        btn_row.addWidget(self._reset_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)


        self._reload()

    def _apply_theme(self):
        QTimer.singleShot(0, self._reload)

    def _reload(self):
        for i in reversed(range(self._form_layout.count())):
            item = self._form_layout.itemAt(i)
            if item and item.widget():
                item.widget().deleteLater()

        try:
            instance = self._config_manager.load()
            

            widget, collect_values = make_nested_form(instance, compact=False)
            
            self._collect_values = collect_values
            self._form_layout.addWidget(widget)
            
        except Exception as e:
            print(f"[DynamicConfigPage] Failed to load config form: {e}")
            error_label = QWidget()
            error_layout = QVBoxLayout(error_label)
            lbl = QLabel(f"Error loading configuration: {e}")
            lbl.setStyleSheet(f"color: {get_theme_color('danger')};")
            error_layout.addWidget(lbl)
            self._form_layout.addWidget(error_label)

    def _save(self):
        if self._collect_values is None:
            return

        try:
            raw = self._collect_values()
            current = self._config_manager.current
            if current is None:
                return

            updated = current.model_copy(update=raw)
            self._config_manager.save(updated)
            
            InfoBar.success(
                title="Saved",
                content="Configuration updated successfully.",
                parent=self,
                duration=2000,
                position=InfoBarPosition.BOTTOM_RIGHT
            )
        except Exception as e:
            print(f"[DynamicConfigPage] Failed to save config: {e}")
            InfoBar.error(
                title="Save Failed",
                content=str(e),
                parent=self,
                duration=3000,
                position=InfoBarPosition.BOTTOM_RIGHT
            )