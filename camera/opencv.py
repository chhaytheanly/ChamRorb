from typing import Optional
import cv2
import numpy as np

from camera.base import Camera
from utils.logger import setup_logger

logger = setup_logger("Camera (OpenCV)")

class OpenCVCamera(Camera):
    def __init__(self, source):
        self.source = source
        self.cap = None

    def start(self) -> None:

        logger.info(f"Starting camera with source: {self.source}")

        self.cap = cv2.VideoCapture(self.source)

        if not self.cap.isOpened():
            raise RuntimeError(f"Failed to open camera source: {self.source}")
        
    def get_frame(self) -> Optional[np.ndarray]:
        if self.cap is None:
            return None
        
        ok, frame = self.cap.read()
        if not ok:
            return None
        
        return frame
    
    def stop(self) -> None:
        if self.cap is not None:
            self.cap.release()

        logger.info(f"Camera with source {self.source} stopped.")