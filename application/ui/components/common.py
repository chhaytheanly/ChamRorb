from PyQt6.QtCore import Qt, pyqtSignal, QSize, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QImage, QPixmap, QColor
from PyQt6.QtWidgets import (
    QHBoxLayout, QLabel, QVBoxLayout, QWidget, QFrame, QSizePolicy
)
from qfluentwidgets import (
    BodyLabel,
    CaptionLabel,
    CardWidget,
    StrongBodyLabel,
    SubtitleLabel,
    IconWidget,
    isDarkTheme,
    FluentIcon,
)

FONT_FAMILY = "'Google Sans Flex', 'Preahvihear', 'JetBrains Mono', 'Fira Code', sans-serif"
FONT_FAMILY_CSS = '"Google Sans Flex", "Preahvihear", "JetBrains Mono", "Fira Code", "Consolas", "Monospace", "sans-serif"'


class FontSize:
    CAPTION = 11
    BODY = 13
    SUBTITLE = 16
    TITLE = 18
    STAT = 26


class Spacing:
    PAGE = 24
    SECTION = 16
    FIELD = 8
    TIGHT = 4


def apply_global_stylesheet(app):
    """Apply a theme-aware global stylesheet."""
    if isDarkTheme():
        handle_color = "#4a4a4a"
        handle_hover = "#5a5a5a"
        tooltip_bg = "#2d2d2d"
        tooltip_border = "#3f3f3f"
        tooltip_text = "#e0e0e0"
        selection_bg = "rgba(37, 99, 235, 0.3)"
        selection_text = "#ffffff"
    else:
        handle_color = "#c0c0c0"
        handle_hover = "#a0a0a0"
        tooltip_bg = "#ffffff"
        tooltip_border = "#e0e0e0"
        tooltip_text = "#333333"
        selection_bg = "rgba(37, 99, 235, 0.15)"
        selection_text = "#000000"

    app.setStyleSheet(f"""
        QApplication {{
            font-family: {FONT_FAMILY_CSS};
        }}

        QScrollBar:vertical {{
            background: transparent;
            width: 8px;
            margin: 0;
        }}
        QScrollBar::handle:vertical {{
            background: {handle_color};
            border-radius: 4px;
            min-height: 30px;
        }}
        QScrollBar::handle:vertical:hover {{
            background: {handle_hover};
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0;
        }}
        QScrollBar:horizontal {{
            background: transparent;
            height: 8px;
            margin: 0;
        }}
        QScrollBar::handle:horizontal {{
            background: {handle_color};
            border-radius: 4px;
            min-width: 30px;
        }}
        QScrollBar::handle:horizontal:hover {{
            background: {handle_hover};
        }}
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
            width: 0;
        }}

        QToolTip {{
            background: {tooltip_bg};
            border: 1px solid {tooltip_border};
            border-radius: 4px;
            color: {tooltip_text};
            padding: 4px 8px;
            font-size: 11px;
        }}

        QWidget:focus {{
            outline: none;
        }}

        QListView, QTreeView, QTableView {{
            outline: none;
        }}
        QListView::item:selected, QTreeView::item:selected, QTableView::item:selected {{
            background: {selection_bg};
            color: {selection_text};
        }}
    """)


def hex_to_rgba(hex_color: str, alpha: float) -> str:
    """Converts a hex color string to an rgba() string for stylesheets."""
    hex_color = hex_color.lstrip('#')
    if len(hex_color) == 8:
        hex_color = hex_color[:6]
    r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def get_theme_color(role: str) -> str:
    """Returns theme-aware hex colors for custom styling."""
    if isDarkTheme():
        colors = {
            "text_primary": "#FFFFFF",
            "text_secondary": "#A0A0A0",
            "text_muted": "#6A6A6A",
            "text_accent": "#2563EB",
            "bg_surface": "#1E1E1E",
            "bg_panel": "#252526",
            "bg_panel_hover": "#2D2D2D",
            "bg_input": "#333333",
            "bg_input_focus": "#3C3C3C",
            "border_subtle": "#3F3F3F",
            "border_focus": "#2563EB",
            "border_error": "#D13438",
            "success": "#4EC9B0",
            "danger": "#F14C4C",
            "warning": "#DCDCAA",
            "accent": "#2563EB",
            "accent_hover": "#1D4ED8",
            "accent_muted": "rgba(37, 99, 235, 0.15)",
        }
    else:
        colors = {
            "text_primary": "#000000",
            "text_secondary": "#606060",
            "text_muted": "#909090",
            "text_accent": "#2563EB",
            "bg_surface": "#F3F3F3",
            "bg_panel": "#FFFFFF",
            "bg_panel_hover": "#F5F5F5",
            "bg_input": "#FFFFFF",
            "bg_input_focus": "#F0F0F0",
            "border_subtle": "#E0E0E0",
            "border_focus": "#2563EB",
            "border_error": "#D13438",
            "success": "#107C10",
            "danger": "#D13438",
            "warning": "#CC6600",
            "accent": "#2563EB",
            "accent_hover": "#1D4ED8",
            "accent_muted": "rgba(37, 99, 235, 0.1)",
        }
    return colors.get(role, "#000000")


def get_qcolor(role: str) -> QColor:
    """Returns a QColor for the given theme role."""
    return QColor(get_theme_color(role))


class PageHeader(QWidget):
    def __init__(self, title: str, subtitle: str = "", icon=None, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 8)
        layout.setSpacing(6)

        title_row = QHBoxLayout()
        title_row.setSpacing(10)
        if icon:
            icon_widget = IconWidget(icon, self)
            icon_widget.setFixedSize(24, 24)
            title_row.addWidget(icon_widget)

        self._title_label = SubtitleLabel(title, self)
        title_row.addWidget(self._title_label)
        title_row.addStretch()
        layout.addLayout(title_row)

        self._subtitle_label = None
        if subtitle:
            self._subtitle_label = BodyLabel(subtitle, self)
            self._subtitle_label.setWordWrap(True)
            layout.addWidget(self._subtitle_label)

        self._separator = QFrame(self)
        self._separator.setFrameShape(QFrame.Shape.HLine)
        self._separator.setFixedHeight(1)
        layout.addWidget(self._separator)

        self._apply_theme()

    def _apply_theme(self):
        self._title_label.setStyleSheet(f"color: {get_theme_color('text_primary')}; background: transparent;")
        if self._subtitle_label:
            self._subtitle_label.setStyleSheet(f"color: {get_theme_color('text_secondary')}; background: transparent;")
        self._separator.setStyleSheet(f"background: {get_theme_color('border_subtle')}; border: none;")


class StatCard(CardWidget):
    value_changed = pyqtSignal(str)

    def __init__(self, title: str, value: str = "\u2014", unit: str = "", icon=None, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(180)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)
        
        header_row = QHBoxLayout()
        header_row.setSpacing(8)
        if icon:
            icon_w = IconWidget(icon, self)
            icon_w.setFixedSize(16, 16)
            header_row.addWidget(icon_w)
            
        self._label = CaptionLabel(title.upper(), self)
        header_row.addWidget(self._label)
        header_row.addStretch()
        layout.addLayout(header_row)
        
        row = QHBoxLayout()
        row.setSpacing(6)
        self.value_label = SubtitleLabel(value, self)
        row.addWidget(self.value_label)
        
        self._unit_label = None
        if unit:
            self._unit_label = CaptionLabel(unit, self)
            row.addWidget(self._unit_label, alignment=Qt.AlignmentFlag.AlignBottom)
            
        row.addStretch()
        layout.addLayout(row)

        self._apply_theme()

    def _apply_theme(self):
        self._label.setStyleSheet(
            f"font-weight: 600; letter-spacing: 0.5px; color: {get_theme_color('text_secondary')}; background: transparent;"
        )
        self.value_label.setStyleSheet(
            f"font-size: {FontSize.STAT}px; font-weight: 700; color: {get_theme_color('text_primary')}; font-family: {FONT_FAMILY}; background: transparent;"
        )
        if self._unit_label:
            self._unit_label.setStyleSheet(f"color: {get_theme_color('text_secondary')}; font-weight: 500; background: transparent;")

    def set_value(self, value: str):
        if self.value_label.text() != value:
            self.value_label.setText(value)
            self.value_changed.emit(value)


class StatusPill(QWidget):
    def __init__(self, name: str, parent=None):
        super().__init__(parent)
        self._name = name
        self._connected = False
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 5, 10, 5)
        layout.setSpacing(8)
        
        self.dot = QLabel(self)
        self.dot.setFixedSize(8, 8)
        layout.addWidget(self.dot)
        
        self.label = CaptionLabel(self)
        layout.addWidget(self.label)
        
        self.set_connected(False)

    def _apply_theme(self):
        self.set_connected(self._connected)

    def set_connected(self, connected: bool):
        self._connected = connected
        color = get_theme_color("success") if connected else get_theme_color("danger")
        status_text = "online" if connected else "offline"
        
        self.dot.setStyleSheet(f"background: {color}; border-radius: 4px;")
        self.label.setText(f"{self._name} {status_text}")
        self.label.setStyleSheet(f"color: {color}; font-weight: 500; font-family: {FONT_FAMILY};")
        
        bg_alpha = 0.15 if not isDarkTheme() else 0.2
        border_alpha = 0.4
        self.setStyleSheet(
            f"background: {hex_to_rgba(color, bg_alpha)}; "
            f"border: 1px solid {hex_to_rgba(color, border_alpha)}; "
            f"border-radius: 12px;"
        )


class VideoFeed(CardWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(480, 320)
        self._last_image = QImage()
        self._last_size = QSize()
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.preview = QLabel(self)
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setText("Waiting for camera feed...")
        layout.addWidget(self.preview, 1)
        
        # Footer
        self._footer = QWidget(self)
        self._footer.setFixedHeight(40)
        footer_layout = QHBoxLayout(self._footer)
        footer_layout.setContentsMargins(16, 0, 16, 0)
        
        # Live indicator
        live_indicator = QHBoxLayout()
        live_indicator.setSpacing(6)
        self.live_dot = QLabel(self._footer)
        self.live_dot.setFixedSize(8, 8)
        live_indicator.addWidget(self.live_dot)
        self._live_label = StrongBodyLabel("LIVE", self._footer)
        live_indicator.addWidget(self._live_label)
        live_indicator.addStretch()
        footer_layout.addLayout(live_indicator)

        from qfluentwidgets import ToolButton, FluentIcon
        self.pause_btn = ToolButton(FluentIcon.PAUSE, self._footer)
        self.pause_btn.setToolTip("Pause/Resume video feed")
        self.pause_btn.setFixedSize(28, 28)
        self.screenshot_btn = ToolButton(FluentIcon.CAMERA, self._footer)
        self.screenshot_btn.setToolTip("Take screenshot")
        self.screenshot_btn.setFixedSize(28, 28)
        
        footer_layout.addWidget(self.pause_btn)
        footer_layout.addWidget(self.screenshot_btn)
        footer_layout.addSpacing(16)
        
        self.count = StrongBodyLabel("Count: 0", self._footer)
        footer_layout.addWidget(self.count)
        
        layout.addWidget(self._footer)

        self._is_paused = False
        self.pause_btn.clicked.connect(self._toggle_pause)
        self.screenshot_btn.clicked.connect(self._take_screenshot)

        self._apply_theme()

    def _toggle_pause(self):
        self._is_paused = not self._is_paused
        from qfluentwidgets import FluentIcon
        self.pause_btn.setIcon(FluentIcon.PLAY if self._is_paused else FluentIcon.PAUSE)

    def _take_screenshot(self):
        if not self._last_image.isNull():
            from datetime import datetime
            import os
            os.makedirs("screenshots", exist_ok=True)
            filename = f"screenshots/capture_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            self._last_image.save(filename)
            from qfluentwidgets import InfoBar, InfoBarPosition
            from PyQt6.QtCore import Qt
            InfoBar.success("Screenshot Saved", f"Saved to {filename}", duration=2000, orient=Qt.Orientation.Horizontal, position=InfoBarPosition.BOTTOM_RIGHT, parent=self.window())

    def _apply_theme(self):
        self.preview.setStyleSheet(
            f"background: {get_theme_color('bg_panel')}; "
            f"color: {get_theme_color('text_secondary')}; "
            f"border-radius: 8px;"
        )
        self._footer.setStyleSheet(
            f"background: {get_theme_color('bg_panel')}; "
            f"border-bottom-left-radius: 8px; border-bottom-right-radius: 8px;"
        )
        self.live_dot.setStyleSheet("background: #FF4444; border-radius: 4px;")
        self._live_label.setStyleSheet(f"color: #FF4444; font-size: {FontSize.BODY}px; background: transparent;")
        self.count.setStyleSheet(f"color: {get_theme_color('text_primary')}; font-size: {FontSize.BODY}px; background: transparent;")

    def set_frame(self, image: QImage):
        if image.isNull() or self._is_paused:
            return
        self._last_image = image.copy()
        self._last_size = QSize()
        self._render()

    def set_count(self, count: int):
        self.count.setText(f"Count: {count}")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._render()

    def _render(self):
        if self._last_image.isNull():
            return
            
        current_size = self.preview.size()
        if current_size.width() < 2 or current_size.height() < 2:
            return
            
        if current_size == self._last_size:
            return
            
        self._last_size = current_size
        
        pixmap = QPixmap.fromImage(self._last_image).scaled(
            current_size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.preview.setPixmap(pixmap)


class ConnectionIndicator(QWidget):
    def __init__(self, name: str, parent=None):
        super().__init__(parent)
        self._name = name
        self._connected = False
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        self.dot = QLabel(self)
        self.dot.setFixedSize(8, 8)
        layout.addWidget(self.dot)
        
        self.label = CaptionLabel(name, self)
        layout.addWidget(self.label)
        layout.addStretch()
        
        self.set_status(False)

    def _apply_theme(self):
        self.set_status(self._connected)

    def set_status(self, connected: bool):
        self._connected = connected
        color = get_theme_color("success") if connected else get_theme_color("danger")
        self.dot.setStyleSheet(f"background: {color}; border-radius: 4px;")
        self.label.setStyleSheet(f"color: {get_theme_color('text_primary')}; font-weight: 500; font-family: {FONT_FAMILY}; background: transparent;")


class MiniStat(QWidget):
    def __init__(self, label: str, value: str = "\u2014", parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        self._label = CaptionLabel(label, self)
        layout.addWidget(self._label)
        
        self.value_label = StrongBodyLabel(value, self)
        layout.addWidget(self.value_label)
        layout.addStretch()

        self._apply_theme()

    def _apply_theme(self):
        self._label.setStyleSheet(f"color: {get_theme_color('text_secondary')}; background: transparent;")
        self.value_label.setStyleSheet(
            f"color: {get_theme_color('text_primary')}; font-family: {FONT_FAMILY}; background: transparent;"
        )

    def set_value(self, value: str):
        self.value_label.setText(value)


class AccordionSection(QWidget):
    """Collapsible section with smooth expand/collapse animation."""
    
    def __init__(self, title: str, expanded: bool = False, parent=None):
        super().__init__(parent)
        self._title = title
        self._expanded = expanded
        self._animation = QPropertyAnimation(self, b"maximumHeight")
        self._animation.setDuration(200)
        self._animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        self._build_ui()
        self._update_arrow()
        if not expanded:
            self.content_widget.setMaximumHeight(0)
        
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header button
        self.header = QFrame(self)
        self.header.setCursor(Qt.CursorShape.PointingHandCursor)
        self.header.setFixedHeight(44)
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(16, 0, 16, 0)
        header_layout.setSpacing(12)
        
        self.arrow_label = QLabel("\u25b8", self.header)
        self.arrow_label.setFixedWidth(16)
        header_layout.addWidget(self.arrow_label)
        
        self._title_label = StrongBodyLabel(self._title, self.header)
        header_layout.addWidget(self._title_label)
        header_layout.addStretch()
        
        # Optional badge
        self.badge = QLabel("", self.header)
        self.badge.hide()
        header_layout.addWidget(self.badge)
        
        layout.addWidget(self.header)
        
        # Content area
        self.content_widget = QWidget(self)
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(16, 12, 16, 16)
        self.content_layout.setSpacing(12)
        
        layout.addWidget(self.content_widget)
        
        # Connect header click
        self.header.mousePressEvent = self._on_header_click

        self._apply_theme()

    def _apply_theme(self):
        self.header.setStyleSheet(f"""
            QFrame {{
                background: {get_theme_color('bg_surface')};
                border: 1px solid {get_theme_color('border_subtle')};
                border-radius: 6px;
            }}
            QFrame:hover {{
                background: {get_theme_color('bg_panel_hover')};
            }}
        """)
        self.arrow_label.setStyleSheet(f"color: {get_theme_color('text_secondary')}; font-size: {FontSize.BODY}px; background: transparent;")
        self._title_label.setStyleSheet(f"color: {get_theme_color('text_primary')}; font-size: {FontSize.BODY}px; background: transparent;")
        self.badge.setStyleSheet(f"""
            color: {get_theme_color('text_muted')};
            font-size: {FontSize.CAPTION}px;
            padding: 2px 8px;
            background: {get_theme_color('bg_input')};
            border-radius: 10px;
            font-family: {FONT_FAMILY};
        """)
        self.content_widget.setStyleSheet(f"""
            QWidget {{
                background: {get_theme_color('bg_panel')};
                border: 1px solid {get_theme_color('border_subtle')};
                border-top: none;
                border-radius: 0 0 6px 6px;
            }}
        """)
        
    def _on_header_click(self, event):
        self.set_expanded(not self._expanded)
        
    def set_expanded(self, expanded: bool):
        if self._expanded == expanded:
            return
        self._expanded = expanded
        self._update_arrow()
        
        if expanded:
            self.content_widget.show()
            self._animation.stop()
            self._animation.setStartValue(0)
            self._animation.setEndValue(self.content_widget.sizeHint().height())
            self._animation.start()
        else:
            self._animation.stop()
            self._animation.setStartValue(self.content_widget.height())
            self._animation.setEndValue(0)
            self._animation.finished.connect(lambda: self.content_widget.hide())
            self._animation.start()
            
    def _update_arrow(self):
        self.arrow_label.setText("▾" if self._expanded else "▸")
        
    def add_widget(self, widget):
        """Add a widget to the content area."""
        self.content_layout.addWidget(widget)
        
    def add_layout(self, layout):
        """Add a layout to the content area."""
        self.content_layout.addLayout(layout)
        
    def set_badge(self, text: str):
        """Set a badge text on the header (e.g., field count)."""
        if text:
            self.badge.setText(text)
            self.badge.show()
        else:
            self.badge.hide()