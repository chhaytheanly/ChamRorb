from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget
from qfluentwidgets import (
    BodyLabel,
    CaptionLabel,
    CardWidget,
    StrongBodyLabel,
    SubtitleLabel,
    IconWidget,
    isDarkTheme,
    FluentIcon
)


def hex_to_rgba(hex_color: str, alpha: float) -> str:
    """Converts a hex color string to an rgba() string for stylesheets."""
    hex_color = hex_color.lstrip('#')
    if len(hex_color) == 8:  # Strip existing alpha if present
        hex_color = hex_color[:6]
    r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def get_theme_color(role: str) -> str:
    """Returns theme-aware hex colors for custom styling."""
    if isDarkTheme():
        colors = {
            "text_primary": "#FFFFFF",
            "text_secondary": "#A0A0A0",
            "bg_subtle": "#383838",
            "success": "#107C10",
            "danger": "#D13438",
        }
    else:
        colors = {
            "text_primary": "#000000",
            "text_secondary": "#606060",
            "bg_subtle": "#F3F3F3",
            "success": "#107C10",
            "danger": "#D13438",
        }
    return colors.get(role, "#000000")


class PageHeader(QWidget):
    def __init__(self, title: str, subtitle: str = "", icon=None, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 16)
        layout.setSpacing(6)

        # Title row with optional icon
        title_row = QHBoxLayout()
        title_row.setSpacing(10)
        if icon:
            icon_widget = IconWidget(icon, self)
            icon_widget.setFixedSize(24, 24)
            title_row.addWidget(icon_widget)
        
        title_label = SubtitleLabel(title, self)
        title_row.addWidget(title_label)
        title_row.addStretch()
        layout.addLayout(title_row)

        if subtitle:
            caption = BodyLabel(subtitle, self)
            caption.setWordWrap(True)
            caption.setStyleSheet(f"color: {get_theme_color('text_secondary')};")
            layout.addWidget(caption)


class StatCard(CardWidget):
    value_changed = pyqtSignal(str)

    def __init__(self, title: str, value: str = "\u2014", unit: str = "", icon=None, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(120)
        self.setMinimumWidth(200)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(10)
        
        # Header row with title and optional icon
        header_row = QHBoxLayout()
        header_row.setSpacing(8)
        if icon:
            icon_w = IconWidget(icon, self)
            icon_w.setFixedSize(16, 16)
            header_row.addWidget(icon_w)
            
        label = CaptionLabel(title.upper(), self)
        label.setStyleSheet(f"font-weight: 600; letter-spacing: 0.5px; color: {get_theme_color('text_secondary')};")
        header_row.addWidget(label)
        header_row.addStretch()
        layout.addLayout(header_row)
        
        # Value row
        row = QHBoxLayout()
        row.setSpacing(6)
        self.value_label = SubtitleLabel(value, self)
        self.value_label.setStyleSheet(f"font-size: 28px; font-weight: 700; color: {get_theme_color('text_primary')};")
        row.addWidget(self.value_label)
        
        if unit:
            unit_label = CaptionLabel(unit, self)
            unit_label.setStyleSheet(f"color: {get_theme_color('text_secondary')}; font-weight: 500;")
            row.addWidget(unit_label, alignment=Qt.AlignmentFlag.AlignBottom)
            
        row.addStretch()
        layout.addLayout(row)

    def set_value(self, value: str):
        if self.value_label.text() != value:
            self.value_label.setText(value)
            self.value_changed.emit(value)


class StatusPill(QWidget):
    def __init__(self, name: str, parent=None):
        super().__init__(parent)
        self._name = name
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(8)
        
        self.dot = QLabel(self)
        self.dot.setFixedSize(8, 8)
        layout.addWidget(self.dot)
        
        self.label = CaptionLabel(self)
        layout.addWidget(self.label)
        
        self.set_connected(False)

    def set_connected(self, connected: bool):
        color = get_theme_color("success") if connected else get_theme_color("danger")
        status_text = "online" if connected else "offline"
        
        self.dot.setStyleSheet(f"background: {color}; border-radius: 4px;")
        self.label.setText(f"{self._name} {status_text}")
        self.label.setStyleSheet(f"color: {color}; font-weight: 500;")
        
        # Use rgba for background/border to ensure cross-platform compatibility
        bg_alpha = 0.12 if not isDarkTheme() else 0.18
        border_alpha = 0.4
        self.setStyleSheet(
            f"background: {hex_to_rgba(color, bg_alpha)}; "
            f"border: 1px solid {hex_to_rgba(color, border_alpha)}; "
            f"border-radius: 14px;"
        )


class VideoFeed(CardWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(480, 320)
        self._last_image = QImage()
        self._last_size = QSize()  # Cache size to prevent unnecessary re-scaling
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.preview = QLabel(self)
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setStyleSheet(
            f"background: {get_theme_color('bg_subtle')}; color: {get_theme_color('text_secondary')}; border-radius: 8px;"
        )
        self.preview.setText("Waiting for camera feed...")
        layout.addWidget(self.preview, 1)
        
        # Footer
        footer = QWidget(self)
        footer.setStyleSheet(
            f"background: {get_theme_color('bg_subtle')}; border-bottom-left-radius: 8px; border-bottom-right-radius: 8px;"
        )
        footer.setFixedHeight(40)
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(16, 0, 16, 0)
        
        # Live indicator
        live_indicator = QHBoxLayout()
        live_indicator.setSpacing(6)
        self.live_dot = QLabel(footer)
        self.live_dot.setFixedSize(8, 8)
        self.live_dot.setStyleSheet("background: #FF4444; border-radius: 4px;")
        live_indicator.addWidget(self.live_dot)
        live_label = StrongBodyLabel("LIVE", footer)
        live_label.setStyleSheet("color: #FF4444; font-size: 13px;")
        live_indicator.addWidget(live_label)
        live_indicator.addStretch()
        footer_layout.addLayout(live_indicator)
        
        self.count = StrongBodyLabel("Count: 0", footer)
        self.count.setStyleSheet(f"color: {get_theme_color('text_primary')}; font-size: 13px;")
        footer_layout.addWidget(self.count)
        
        layout.addWidget(footer)

    def set_frame(self, image: QImage):
        if image.isNull():
            return
        # Deep copy to avoid rendering artifacts if the source image buffer is reused
        self._last_image = image.copy()
        self._last_size = QSize()  # Force re-render on new frame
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
            
        # Optimization: Only scale if the widget size has actually changed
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
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        self.dot = QLabel(self)
        self.dot.setFixedSize(8, 8)
        layout.addWidget(self.dot)
        
        self.label = CaptionLabel(name, self)
        self.label.setStyleSheet(f"color: {get_theme_color('text_primary')}; font-weight: 500;")
        layout.addWidget(self.label)
        layout.addStretch()
        
        self.set_status(False)

    def set_status(self, connected: bool):
        color = get_theme_color("success") if connected else get_theme_color("danger")
        self.dot.setStyleSheet(f"background: {color}; border-radius: 4px;")


class MiniStat(QWidget):
    def __init__(self, label: str, value: str = "\u2014", parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        self.label = CaptionLabel(label, self)
        self.label.setStyleSheet(f"color: {get_theme_color('text_secondary')};")
        layout.addWidget(self.label)
        
        self.value_label = StrongBodyLabel(value, self)
        self.value_label.setStyleSheet(f"color: {get_theme_color('text_primary')};")
        layout.addWidget(self.value_label)
        layout.addStretch()

    def set_value(self, value: str):
        self.value_label.setText(value)