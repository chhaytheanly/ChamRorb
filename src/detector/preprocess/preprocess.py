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

class OnnxPreprocessor:
    def __init__(self, target_h: int, target_w: int, dynamic_size: bool = False, model_type: str = "yolo", use_grayscale: bool = False):
        self.target_h = target_h
        self.target_w = target_w
        self.dynamic_size = dynamic_size
        self.model_type = model_type
        self.use_grayscale = use_grayscale
        
    def update_size(self, h: int, w: int):
        self.target_h = h
        self.target_w = w
        
    def __call__(self, frame: np.ndarray) -> tuple:
        
        if frame.dtype == np.uint8:
            frame = frame.astype(np.float32)
            needs_div_255 = True
            
        elif frame.dtype == np.float32:
            frame = frame.astype(np.float32)
            needs_div_255 = frame.max() > 1.0
        
        else:
            needs_div_255 = frame.max() > 1.0
            
            
        if frame.ndim == 3 and frame.shape[2] == 3:
            rgb = frame[..., ::-1]  # BGR to RGB
        else: 
            rgb = frame
        
        if self.use_grayscale == True:
            gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
            rgb = cv2.merge([gray, gray, gray])
        else:
            rgb = rgb
        
        h, w = rgb.shape[:2]
        target_h, target_w = self.target_h, self.target_w

        if self.model_type == "rtdetr":
            rgb = cv2.resize(rgb, (target_w, target_h), interpolation=cv2.INTER_LINEAR)
            blob = rgb.transpose(2, 0, 1)[np.newaxis, ...].astype(np.float32)
            if needs_div_255:
                blob /= 255.0
            return blob, (target_w / w, target_h / h), 0.0, 0.0
        
        scale = min(target_w / w, target_h / h)
        new_w, new_h = int(round(w * scale)), int(round(h * scale))
        
        if self.dynamic_size or (h != target_h or w != target_w):
            rgb = cv2.resize(rgb, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
            
        pad_x = (target_w - new_w) / 2.0
        pad_y = (target_h - new_h) / 2.0
        
        top, bottom = int(round(pad_y)), int(round(target_h - new_h - pad_y))
        left, right = int(round(pad_x)), int(round(target_w - new_w - pad_x))
        
        rgb = cv2.copyMakeBorder(
            rgb, top, bottom, left, right, cv2.BORDER_CONSTANT, value=114
        )

        blob = rgb.transpose(2, 0, 1)[np.newaxis, ...].astype(np.float32)
        if needs_div_255:
            blob /= 255.0
            
        return blob, scale, pad_x, pad_y

    def unletterbox(self, xyxy: np.ndarray, scale: float, pad_x: float, pad_y: float) -> np.ndarray:
        if xyxy.size == 0:
            return xyxy
        if isinstance(scale, tuple):
            scale_x, scale_y = scale
            xyxy = xyxy / np.array([scale_x, scale_y, scale_x, scale_y])
        else:
            xyxy = (xyxy - np.array([pad_x, pad_y, pad_x, pad_y])) / scale
        return xyxy