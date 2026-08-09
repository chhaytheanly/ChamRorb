from typing import Optional
import cv2
import numpy as np
import threading

from src.camera.base import Camera
from src.utils.logger import setup_logger

logger = setup_logger("Camera (OpenCV)")

class OpenCVCamera(Camera):
    def __init__(self, source):
        self.source = source
        self.cap = None
        self._latest_frame = None
        self.running = False
        self.thread = None

    def start(self) -> None:

        logger.info(f"Starting camera with source: {self.source}")

        self.cap = cv2.VideoCapture(self.source)

        if not self.cap.isOpened():
            raise RuntimeError(f"Failed to open camera source: {self.source}")
        
        self.running = True
        self.thread = threading.Thread(target=self._update, daemon=True)
        self.thread.start()

    def _update(self):
        while self.running:
            ok, frame = self.cap.read()
            if ok:
                self._latest_frame = frame
            else:
                self._latest_frame = None
        
    def get_frame(self) -> Optional[np.ndarray]:
        return self._latest_frame
    
    def stop(self) -> None:
        self.running = False
        if self.thread is not None:
            self.thread.join(timeout=1.0)
        if self.cap is not None:
            self.cap.release()

        logger.info(f"Camera with source {self.source} stopped.")