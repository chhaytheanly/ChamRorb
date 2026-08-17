import os
import time
import cv2
import threading
import logging
from src.utils.logger import setup_logger

logger = setup_logger("Camera (RTSP)")

class RTSPCamera:
    def __init__(self, source: str):
        self.source = source
        self.cap = None
        self.running = False
        self.thread = None
        self.frame = None
        self.lock = threading.Lock()

    def start(self) -> None:
        logger.info(f"Starting RTSP Camera with source: {self.source}")

        if isinstance(self.source, str) and self.source.startswith(("http://", "https://", "rtsp://")):
            ffmpeg_options = "rtsp_transport;tcp|timeout;2000000|max_delay;500000|buffer_size;1024000"
            os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = ffmpeg_options
            self.cap = cv2.VideoCapture(self.source, cv2.CAP_FFMPEG)
        else:
            self.cap = cv2.VideoCapture(self.source)

        if not self.cap.isOpened():
            raise RuntimeError(f"Failed to open RTSP camera source: {self.source}")

        logger.info("RTSP Camera connected!")

        self.running = True
        self.thread = threading.Thread(target=self._update, daemon=True)
        self.thread.start()

    def _update(self):
        while self.running:
            if self.cap is None or not self.cap.isOpened():
                logger.warning("Camera disconnected")
                self._reconnect()
                continue

            ret, frame = self.cap.read()

            if not ret:
                logger.warning("Failed to read frame")
                self.cap.release()
                time.sleep(1)
                self._reconnect()
                continue

            with self.lock:
                self.frame = frame

    def _reconnect(self):
            logger.info("Attempting RTSP reconnect...")
            time.sleep(1)

            os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = (
                "rtsp_transport;tcp|"
                "stimeout;5000000|"
                "buffer_size;1024000|"
                "max_delay;500000"
            )

            self.cap = cv2.VideoCapture(self.source, cv2.CAP_FFMPEG)

            if self.cap.isOpened():
                logger.info("RTSP reconnected")
            else:
                logger.warning("RTSP reconnect failed")

            def read(self):
                with self.lock:
                    if self.frame is None:
                        return None
                return self.frame.copy()

    def stop(self) -> None:
        self.running = False
        if self.thread is not None:
            self.thread.join(timeout=1.0)
        if self.cap is not None:
            self.cap.release()

        logger.info(f"RTSP Camera with source {self.source} stopped.")