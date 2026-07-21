import argparse
import sys

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication

from application.ui.main_window import MainWindow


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

    app = QApplication(sys.argv)
    app.setApplicationName("Jetson Fastener Counter")
    app.setFont(QFont("Segoe UI", 10))

    window = MainWindow(source=args.source, api_url=args.api_url)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
