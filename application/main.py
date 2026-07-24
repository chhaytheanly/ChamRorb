import argparse
import sys

from PyQt6.QtCore import QChar, QCoreApplication, Qt
from PyQt6.QtGui import QFontDatabase
from PyQt6.QtWidgets import QApplication

from qfluentwidgets.common import setFontFamilies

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
    app.setApplicationName("Cham Rorb - ចាំរាប់")

    QFontDatabase.addApplicationFont("application/fonts/GoogleSansFlex-VariableFont.ttf")
    QFontDatabase.addApplicationFont("application/fonts/Preahvihear-Regular.ttf")

    QFontDatabase.addApplicationFallbackFontFamily(QChar.Script.Script_Khmer, "Preahvihear")

    setFontFamilies(["Google Sans Flex", "Preahvihear", "Segoe UI", "Microsoft YaHei", "PingFang SC"])

    apply_global_stylesheet(app)

    window = MainWindow(source=args.source, api_url=args.api_url)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
