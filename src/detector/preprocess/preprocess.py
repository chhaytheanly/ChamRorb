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

        if self.use_grayscale:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            frame = cv2.merge([gray, gray, gray])

        if self.use_downscale:
            h, w = frame.shape[:2]
            frame = cv2.resize(frame, (w // 2, h // 2), interpolation=cv2.INTER_LINEAR)

        if self.enable_tiling:
            h, w = frame.shape[:2]
            tile_size = self.img_size
            stride = int(tile_size * (1 - self.tile_overlap_ratio))

            x_step = list(range(0, w - tile_size + 1, stride))
            if w > tile_size and (w - tile_size) % stride != 0:
                x_step.append(w - tile_size)
            elif w <= tile_size:
                x_step = [0]

            y_step = list(range(0, h - tile_size + 1, stride))
            if h > tile_size and (h - tile_size) % stride != 0:
                y_step.append(h - tile_size)
            elif h <= tile_size:
                y_step = [0]

            tiles = []
            for y in y_step:
                for x in x_step:
                    tile = frame[y : y + tile_size, x : x + tile_size]
            
                    # Handle cases where the original image is smaller than tile_size
                    if tile.shape[0] < tile_size or tile.shape[1] < tile_size:
                        pad_y = max(0, tile_size - tile.shape[0])
                        pad_x = max(0, tile_size - tile.shape[1])
                        tile = cv2.copyMakeBorder(tile, 0, pad_y, 0, pad_x, cv2.BORDER_CONSTANT, value=0)
                        
                    tiles.append(tile)

            frame = np.array(tiles)
            
        return frame
