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
    def __init__(
        self, 
        target_h: int = 640, 
        target_w: int = 640, 
        dynamic_size: bool = False,
        color_space: str = "RGB",     
        tensor_format: str = "NCHW",  
        normalize: bool = True,        
        pad_value: float = 114.0
    ):
        self.target_h = target_h
        self.target_w = target_w
        self.dynamic_size = dynamic_size
        self.color_space = color_space.upper()
        self.tensor_format = tensor_format.upper()
        self.normalize = normalize
        self.pad_value = pad_value

    def __call__(self, frame: np.ndarray) -> tuple:

        if frame.ndim == 2:
            frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)
        elif frame.ndim == 3 and frame.shape[2] == 4:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

        if frame.dtype == np.uint8:
            frame = frame.astype(np.float32)
            needs_div = True
        else:
            frame = frame.astype(np.float32)
            needs_div = frame.max() > 1.5 
            
        if self.normalize and needs_div:
            frame /= 255.0

        if self.color_space == "RGB":
            frame = frame[..., ::-1]  

        h, w = frame.shape[:2]
        
        if self.dynamic_size:
            scale = min(self.target_w / w, self.target_h / h)
            new_w = max(32, int(round(w * scale / 32)) * 32)
            new_h = max(32, int(round(h * scale / 32)) * 32)
            
            frame = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
            pad_x, pad_y = 0.0, 0.0  
        else:
            scale = min(self.target_w / w, self.target_h / h)
            new_w, new_h = int(round(w * scale)), int(round(h * scale))
            
            frame = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
            
            pad_x = (self.target_w - new_w) / 2.0
            pad_y = (self.target_h - new_h) / 2.0
            
            top, bottom = int(round(pad_y)), int(round(self.target_h - new_h - pad_y))
            left, right = int(round(pad_x)), int(round(self.target_w - new_w - pad_x))
            
            frame = cv2.copyMakeBorder(
                frame, top, bottom, left, right, cv2.BORDER_CONSTANT, value=self.pad_value
            )

        if self.tensor_format == "NCHW":
            blob = frame.transpose(2, 0, 1)[np.newaxis, ...]
        elif self.tensor_format == "NHWC":
            blob = frame[np.newaxis, ...]
        else:
            raise ValueError(f"Unsupported tensor format: {self.tensor_format}")
            
        return blob.astype(np.float32), scale, pad_x, pad_y

    def unletterbox(self, xyxy: np.ndarray, scale: float, pad_x: float, pad_y: float) -> np.ndarray:
        if xyxy.size == 0:
            return xyxy
        xyxy = (xyxy - np.array([pad_x, pad_y, pad_x, pad_y])) / scale
        return xyxy