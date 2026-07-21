import argparse
import sys

from PyQt6.QtCore import QCoreApplication, Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication

from application.ui.main_window import MainWindow


def _apply_global_stylesheet(app: QApplication):
    """Apply a global stylesheet for consistent developer-mode dark UI."""
    app.setStyleSheet("""
        /* Base application styling */
        QApplication {
            font-family: "JetBrains Mono", "Fira Code", "Consolas", "Monospace";
        }
        
        /* Scrollbars - thin and subtle */
        QScrollBar:vertical {
            background: transparent;
            width: 8px;
            margin: 0;
        }
        QScrollBar::handle:vertical {
            background: #4a4a4a;
            border-radius: 4px;
            min-height: 30px;
        }
        QScrollBar::handle:vertical:hover {
            background: #5a5a5a;
        }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0;
        }
        QScrollBar:horizontal {
            background: transparent;
            height: 8px;
            margin: 0;
        }
        QScrollBar::handle:horizontal {
            background: #4a4a4a;
            border-radius: 4px;
            min-width: 30px;
        }
        QScrollBar::handle:horizontal:hover {
            background: #5a5a5a;
        }
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
            width: 0;
        }

        /* Tooltips */
        QToolTip {
            background: #2d2d2d;
            border: 1px solid #3f3f3f;
            border-radius: 4px;
            color: #e0e0e0;
            padding: 4px 8px;
            font-size: 11px;
        }

        /* Focus styling */
        QWidget:focus {
            outline: none;
        }
        
        /* Selection */
        QListView, QTreeView, QTableView {
            outline: none;
        }
        QListView::item:selected, QTreeView::item:selected, QTableView::item:selected {
            background: rgba(37, 99, 235, 0.3);
            color: #ffffff;
        }
    """)


def main():
    parser = argparse.ArgumentParser(
        description="Jetson Fastener Counter - PyQt6 Desktop App"
    )
    parser.add_argument(
        "--source",
        type=str,
        default="realsense",
        help='Camera source: "realsense", "mock", video file path, or webcam index',
    )
    parser.add_argument(
        "--api-url",
        type=str,
        default="http://localhost:3000",
        help="Express JS API base URL (default: http://localhost:3000)",
    )
    args = parser.parse_args()

    # Enable high DPI-related attributes only when the Qt binding exposes them.
    for attribute_name in ("AA_EnableHighDpiScaling", "AA_UseHighDpiPixmaps"):
        attribute = getattr(Qt.ApplicationAttribute, attribute_name, None)
        if attribute is not None:
            QCoreApplication.setAttribute(attribute)

    app = QApplication(sys.argv)
    app.setApplicationName("Jetson Fastener Counter")
    
    # Monospace font for developer aesthetic
    mono_font = QFont("JetBrains Mono", 10)
    mono_font.setStyleHint(QFont.StyleHint.Monospace)
    app.setFont(mono_font)

    _apply_global_stylesheet(app)

    window = MainWindow(source=args.source, api_url=args.api_url)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
