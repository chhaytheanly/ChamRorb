import cv2
import numpy as np

from src.camera.base import Camera


class MockCamera(Camera):

    def start(self):
        pass

    def get_frame(self):
        frame = np.zeros((720, 1280, 3), dtype=np.uint8)

        cv2.putText(
            frame,
            "Mock Camera",
            (150, 360),
            cv2.FONT_HERSHEY_SIMPLEX,
            2,
            (255, 255, 255),
            3,
        )

        return frame

    def stop(self):
        pass