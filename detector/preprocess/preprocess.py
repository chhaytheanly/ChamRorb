import cv2
import numpy as np


class Preprocessor:

    def __init__(
        self,
        img_size: int = 640,
        use_grayscale: bool = False,
        use_downscale: bool = False,
        enable_tiling: bool = False,
        tile_overlap_ratio: float = 0.2,
    ):
        self.img_size = img_size
        self.use_grayscale = use_grayscale
        self.use_downscale = use_downscale
        self.enable_tiling = enable_tiling
        self.tile_overlap_ratio = tile_overlap_ratio

    def process(self, frame: np.ndarray) -> np.ndarray:

        frame = frame.copy()

        if self.use_grayscale:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2BGR)

        if self.use_downscale:
            h, w = frame.shape[:2]
            frame = cv2.resize(frame, (w // 2, h // 2))

        if self.img_size > 0:
            frame = cv2.resize(frame, (self.img_size, self.img_size))

        return frame