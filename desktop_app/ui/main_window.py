from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from desktop_app.workers.vision_thread import VisionThread


class MainWindow(QMainWindow):
    def __init__(self, source: str = "realsense", api_url: str = "http://localhost:3000"):
        super().__init__()
        self.setWindowTitle("Jetson Fastener Counter")
        self.setMinimumSize(1280, 720)

        self._session_pending = False
        self._build_ui()

        self.vision_thread = VisionThread(source=source, api_url=api_url)
        self.vision_thread.frame_ready.connect(self._on_frame_ready)
        self.vision_thread.stats_ready.connect(self._on_stats_ready)
        self.vision_thread.session_error.connect(self._on_session_error)
        self.vision_thread.start()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)

        video_layout = QVBoxLayout()
        self.video_label = QLabel()
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        self.video_label.setMinimumSize(640, 480)
        self.video_label.setStyleSheet("background-color: black;")
        video_layout.addWidget(self.video_label)
        main_layout.addLayout(video_layout, stretch=3)

        control_layout = QVBoxLayout()
        control_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.start_btn = QPushButton("Start Session")
        self.start_btn.setMinimumHeight(40)
        self.start_btn.setStyleSheet(
            "background-color: #4CAF50; color: white; font-size: 14px; font-weight: bold;"
        )
        self.start_btn.clicked.connect(self._on_start_clicked)
        control_layout.addWidget(self.start_btn)

        self.stop_btn = QPushButton("Stop Session")
        self.stop_btn.setMinimumHeight(40)
        self.stop_btn.setStyleSheet(
            "background-color: #f44336; color: white; font-size: 14px; font-weight: bold;"
        )
        self.stop_btn.clicked.connect(self._on_stop_clicked)
        self.stop_btn.setEnabled(False)
        control_layout.addWidget(self.stop_btn)

        control_layout.addSpacing(20)

        stats_style = "font-size: 13px; padding: 4px 0;"
        self.lbl_count = QLabel("Total Count: 0")
        self.lbl_count.setStyleSheet(stats_style + "font-size: 18px; font-weight: bold; color: #4CAF50;")
        control_layout.addWidget(self.lbl_count)

        self.lbl_fps = QLabel("FPS: 0.0")
        self.lbl_fps.setStyleSheet(stats_style)
        control_layout.addWidget(self.lbl_fps)

        self.lbl_inference = QLabel("Inference: 0.0 ms")
        self.lbl_inference.setStyleSheet(stats_style)
        control_layout.addWidget(self.lbl_inference)

        self.lbl_tracks = QLabel("Tracks: 0")
        self.lbl_tracks.setStyleSheet(stats_style)
        control_layout.addWidget(self.lbl_tracks)

        self.lbl_detections = QLabel("Detections: 0 / 0")
        self.lbl_detections.setStyleSheet(stats_style)
        control_layout.addWidget(self.lbl_detections)

        self.lbl_session = QLabel("Session: PAUSED")
        self.lbl_session.setStyleSheet(stats_style + "color: #FF9800; font-weight: bold;")
        control_layout.addWidget(self.lbl_session)

        control_layout.addStretch()
        main_layout.addLayout(control_layout, stretch=1)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Connecting...")

    def _on_frame_ready(self, qimage: QImage):
        pixmap = QPixmap.fromImage(qimage)
        scaled = pixmap.scaled(
            self.video_label.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.video_label.setPixmap(scaled)

    def _on_stats_ready(self, stats: dict):
        if "error" in stats:
            self.status_bar.showMessage(f"Error: {stats['error']}")
            return

        self.lbl_count.setText(f"Total Count: {stats['count']}")
        self.lbl_fps.setText(f"FPS: {stats['fps']}")
        self.lbl_inference.setText(f"Inference: {stats['inference_ms']} ms")
        self.lbl_tracks.setText(f"Tracks: {stats['tracks']}")
        self.lbl_detections.setText(
            f"Detections: {stats['raw_detections']} / {stats['filtered_detections']}"
        )

        if stats["running"]:
            self._session_pending = False
            self.lbl_session.setText(f"Session: {stats['session_name']}")
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(True)
        elif self._session_pending:
            pass
        else:
            self.lbl_session.setText("Session: PAUSED")
            self.start_btn.setEnabled(True)
            self.stop_btn.setEnabled(False)

        camera_status = "Connected" if stats["camera_connected"] else "Disconnected"
        self.status_bar.showMessage(f"Camera: {camera_status}")

    def _on_start_clicked(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Start Session")
        form = QFormLayout(dialog)

        name_input = QLineEdit("PyQt Session")
        operator_input = QLineEdit("local")
        start_btn = QPushButton("Start")
        cancel_btn = QPushButton("Cancel")

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(start_btn)
        btn_layout.addWidget(cancel_btn)
        form.addRow("Session name:", name_input)
        form.addRow("Operator:", operator_input)
        form.addRow(btn_layout)

        start_btn.clicked.connect(dialog.accept)
        cancel_btn.clicked.connect(dialog.reject)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        name = name_input.text().strip()
        operator = operator_input.text().strip()
        if not name:
            return

        self.start_btn.setEnabled(False)
        self._session_pending = True
        self.status_bar.showMessage(
            f"Starting session '{name}' (operator: {operator})..."
        )
        self.vision_thread.request_start_session(name, operator)

    def _on_stop_clicked(self):
        self.stop_btn.setEnabled(False)
        self.status_bar.showMessage("Stopping session via Express API...")
        self.vision_thread.request_stop_session()

    def _on_session_error(self, message: str):
        self._session_pending = False
        self.status_bar.showMessage(f"Error: {message}")
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)

    def closeEvent(self, event):
        self.vision_thread.stop()
        event.accept()
