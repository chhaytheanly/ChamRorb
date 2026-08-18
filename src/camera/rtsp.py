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

    def _get_gstreamer_pipeline(self):
        return (
            f"rtspsrc location={self.source} latency=0 protocols=tcp ! "
            "rtph264depay ! h264parse ! nvv4l2decoder ! "
            "nvvidconv ! video/x-raw, format=BGRx ! "
            "videoconvert ! video/x-raw, format=BGR ! "
            "appsink max-buffers=1 drop=true sync=false"
        )

    def start(self) -> None:
        logger.info(f"Starting RTSP Camera with source: {self.source}")

        if isinstance(self.source, str) and self.source.startswith("rtsp://"):
            gstreamer_pipeline = self._get_gstreamer_pipeline()
            self.cap = cv2.VideoCapture(gstreamer_pipeline, cv2.CAP_GSTREAMER)

            if self.cap.isOpened():
                ret = self.cap.grab()
                if not ret:
                    logger.warning("GStreamer connected but failed to grab. Reverting to FFmpeg TCP...")
                    self.cap.release()

            if not self.cap.isOpened():
                ffmpeg_options = "rtsp_transport;tcp|timeout;2000000|max_delay;500000|fflags;nobuffer"
                os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = ffmpeg_options
                self.cap = cv2.VideoCapture(self.source, cv2.CAP_FFMPEG)
        else:
            self.cap = cv2.VideoCapture(self.source)

        if not self.cap.isOpened():
            raise RuntimeError(f"Failed to open camera source: {self.source}")

        logger.info("Camera connected and verified!")
        self.running = True
        self.thread = threading.Thread(target=self._update, daemon=True)
        self.thread.start()

    def _update(self):
        while self.running:
            if self.cap is None or not self.cap.isOpened():
                logger.warning("Camera disconnected")
                self._reconnect()
                continue

            ret = self.cap.grab()
            if not ret:
                logger.warning("Failed to grab frame")
                self.cap.release()
                time.sleep(1)
                self._reconnect()
                continue

            ret, frame = self.cap.retrieve()
            if ret:
                with self.lock:
                    self.frame = frame

    def _reconnect(self):
        logger.info("Attempting camera reconnect...")
        time.sleep(1)

        if isinstance(self.source, str) and self.source.startswith("rtsp://"):
            gstreamer_pipeline = self._get_gstreamer_pipeline()
            self.cap = cv2.VideoCapture(gstreamer_pipeline, cv2.CAP_GSTREAMER)
            working = False
            if self.cap.isOpened():
                working = self.cap.grab()
                if not working:
                    self.cap.release()

            if not working:
                ffmpeg_options = "rtsp_transport;tcp|timeout;2000000|max_delay;500000|fflags;nobuffer"
                os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = ffmpeg_options
                self.cap = cv2.VideoCapture(self.source, cv2.CAP_FFMPEG)
        else:
            self.cap = cv2.VideoCapture(self.source)

        if self.cap.isOpened():
            logger.info("Camera reconnected")
        else:
            logger.warning("Camera reconnect failed")

    def get_frame(self):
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

        logger.info(f"Camera with source {self.source} stopped.")