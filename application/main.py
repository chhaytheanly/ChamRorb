import argparse
import sys

from PyQt6.QtCore import QCoreApplication, Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication

from application.ui.main_window import MainWindow
from application.ui.components import apply_global_stylesheet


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

    for attribute_name in ("AA_EnableHighDpiScaling", "AA_UseHighDpiPixmaps"):
        attribute = getattr(Qt.ApplicationAttribute, attribute_name, None)
        if attribute is not None:
            QCoreApplication.setAttribute(attribute)

    app = QApplication(sys.argv)
    app.setApplicationName("Jetson Fastener Counter")

    mono_font = QFont("JetBrains Mono", 10)
    mono_font.setStyleHint(QFont.StyleHint.Monospace)
    app.setFont(mono_font)

    apply_global_stylesheet(app)

    window = MainWindow(source=args.source, api_url=args.api_url)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
