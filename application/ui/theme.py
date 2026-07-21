from PyQt6.QtGui import QPalette, QColor
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt


LIGHT_PALETTE = {
    "window": "#ffffff",
    "window_text": "#0a0a0a",
    "base": "#ffffff",
    "alternate_base": "#f5f5f5",
    "tooltip_base": "#0a0a0a",
    "tooltip_text": "#fafafa",
    "text": "#0a0a0a",
    "button": "#f5f5f5",
    "button_text": "#0a0a0a",
    "bright_text": "#ffffff",
    "link": "#2563eb",
    "highlight": "#2563eb",
    "highlighted_text": "#ffffff",
    "light": "#e5e5e5",
    "midlight": "#d4d4d4",
    "mid": "#a3a3a3",
    "dark": "#737373",
    "shadow": "#525252",
    "disabled_text": "#a3a3a3",
}

DARK_PALETTE = {
    "window": "#1a1a2e",
    "window_text": "#e5e5e5",
    "base": "#16213e",
    "alternate_base": "#1a1a2e",
    "tooltip_base": "#e5e5e5",
    "tooltip_text": "#1a1a2e",
    "text": "#e5e5e5",
    "button": "#16213e",
    "button_text": "#e5e5e5",
    "bright_text": "#ffffff",
    "link": "#60a5fa",
    "highlight": "#3b82f6",
    "highlighted_text": "#ffffff",
    "light": "#0f3460",
    "midlight": "#1a1a2e",
    "mid": "#533483",
    "dark": "#0f3460",
    "shadow": "#0a0a1a",
    "disabled_text": "#737373",
}

LIGHT_CSS = """
QMainWindow, QWidget { background-color: #f5f5f5; color: #0a0a0a; }
QMenuBar { background: #ffffff; border-bottom: 1px solid #e5e5e5; }
QMenuBar::item:selected { background: #f5f5f5; }
QStatusBar { background: #ffffff; border-top: 1px solid #e5e5e5; color: #737373; }
QToolTip { background: #0a0a0a; color: #fafafa; border: none; padding: 4px 8px; border-radius: 4px; }
QScrollBar:vertical { background: #f5f5f5; width: 8px; }
QScrollBar::handle:vertical { background: #d4d4d4; border-radius: 4px; min-height: 30px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { background: #f5f5f5; height: 8px; }
QScrollBar::handle:horizontal { background: #d4d4d4; border-radius: 4px; min-width: 30px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QGroupBox { border: 1px solid #e5e5e5; border-radius: 8px; margin-top: 16px; padding: 16px 12px 12px; background: #ffffff; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 6px; color: #0a0a0a; font-weight: 600; }
QDoubleSpinBox, QSpinBox, QLineEdit, QComboBox { border: 1px solid #e5e5e5; border-radius: 6px; padding: 6px 10px; background: #ffffff; color: #0a0a0a; min-height: 20px; }
QDoubleSpinBox:focus, QSpinBox:focus, QLineEdit:focus, QComboBox:focus { border-color: #2563eb; }
QComboBox::drop-down { border: none; width: 24px; }
QComboBox::down-arrow { image: none; border-left: 4px solid transparent; border-right: 4px solid transparent; border-top: 6px solid #737373; margin-right: 6px; }
QComboBox QAbstractItemView { border: 1px solid #e5e5e5; background: #ffffff; selection-background-color: #2563eb; selection-color: #ffffff; }
QCheckBox { spacing: 8px; }
QCheckBox::indicator { width: 18px; height: 18px; border: 2px solid #d4d4d4; border-radius: 4px; background: #ffffff; }
QCheckBox::indicator:checked { background: #2563eb; border-color: #2563eb; }
QSlider::groove:horizontal { height: 6px; background: #e5e5e5; border-radius: 3px; }
QSlider::handle:horizontal { background: #2563eb; width: 18px; height: 18px; margin: -6px 0; border-radius: 9px; }
QSlider::sub-page:horizontal { background: #2563eb; border-radius: 3px; }
QProgressBar { border: none; border-radius: 4px; background: #e5e5e5; text-align: center; color: #0a0a0a; }
QProgressBar::chunk { background: #2563eb; border-radius: 4px; }
"""

DARK_CSS = """
QMainWindow, QWidget { background-color: #1a1a2e; color: #e5e5e5; }
QMenuBar { background: #16213e; border-bottom: 1px solid #0f3460; }
QMenuBar::item:selected { background: #0f3460; }
QStatusBar { background: #16213e; border-top: 1px solid #0f3460; color: #a3a3a3; }
QToolTip { background: #e5e5e5; color: #1a1a2e; border: none; padding: 4px 8px; border-radius: 4px; }
QScrollBar:vertical { background: #1a1a2e; width: 8px; }
QScrollBar::handle:vertical { background: #0f3460; border-radius: 4px; min-height: 30px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { background: #1a1a2e; height: 8px; }
QScrollBar::handle:horizontal { background: #0f3460; border-radius: 4px; min-width: 30px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QGroupBox { border: 1px solid #0f3460; border-radius: 8px; margin-top: 16px; padding: 16px 12px 12px; background: #16213e; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 6px; color: #e5e5e5; font-weight: 600; }
QDoubleSpinBox, QSpinBox, QLineEdit, QComboBox { border: 1px solid #0f3460; border-radius: 6px; padding: 6px 10px; background: #16213e; color: #e5e5e5; min-height: 20px; }
QDoubleSpinBox:focus, QSpinBox:focus, QLineEdit:focus, QComboBox:focus { border-color: #3b82f6; }
QComboBox::drop-down { border: none; width: 24px; }
QComboBox::down-arrow { image: none; border-left: 4px solid transparent; border-right: 4px solid transparent; border-top: 6px solid #a3a3a3; margin-right: 6px; }
QComboBox QAbstractItemView { border: 1px solid #0f3460; background: #16213e; selection-background-color: #3b82f6; selection-color: #ffffff; color: #e5e5e5; }
QCheckBox { spacing: 8px; color: #e5e5e5; }
QCheckBox::indicator { width: 18px; height: 18px; border: 2px solid #0f3460; border-radius: 4px; background: #16213e; }
QCheckBox::indicator:checked { background: #3b82f6; border-color: #3b82f6; }
QSlider::groove:horizontal { height: 6px; background: #0f3460; border-radius: 3px; }
QSlider::handle:horizontal { background: #3b82f6; width: 18px; height: 18px; margin: -6px 0; border-radius: 9px; }
QSlider::sub-page:horizontal { background: #3b82f6; border-radius: 3px; }
QProgressBar { border: none; border-radius: 4px; background: #0f3460; text-align: center; color: #e5e5e5; }
QProgressBar::chunk { background: #3b82f6; border-radius: 4px; }
"""


class ThemeManager:
    _instance = None
    _dark_mode = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def toggle(cls):
        cls._dark_mode = not cls._dark_mode
        return cls._dark_mode

    @classmethod
    def is_dark(cls):
        return cls._dark_mode

    @classmethod
    def apply_theme(cls, app: QApplication, dark: bool = False):
        cls._dark_mode = dark
        palette = QPalette()
        src = DARK_PALETTE if dark else LIGHT_PALETTE
        for role_name, color_hex in src.items():
            role = getattr(QPalette.ColorRole, role_name.upper(), None)
            if role is not None:
                palette.setColor(role, QColor(color_hex))
        app.setPalette(palette)
        css = DARK_CSS if dark else LIGHT_CSS
        app.setStyleSheet(css)

    @classmethod
    def card_bg(cls):
        return "#16213e" if cls._dark_mode else "#ffffff"

    @classmethod
    def card_border(cls):
        return "#0f3460" if cls._dark_mode else "#e5e5e5"

    @classmethod
    def text_primary(cls):
        return "#e5e5e5" if cls._dark_mode else "#0a0a0a"

    @classmethod
    def text_muted(cls):
        return "#a3a3a3" if cls._dark_mode else "#737373"

    @classmethod
    def accent(cls):
        return "#3b82f6" if cls._dark_mode else "#2563eb"

    @classmethod
    def success(cls):
        return "#10b981"

    @classmethod
    def danger(cls):
        return "#ef4444"

    @classmethod
    def warning(cls):
        return "#f59e0b"

    @classmethod
    def surface(cls):
        return "#16213e" if cls._dark_mode else "#f5f5f5"

    @classmethod
    def sidebar_bg(cls):
        return "#16213e" if cls._dark_mode else "#ffffff"
