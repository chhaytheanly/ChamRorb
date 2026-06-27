from ultralytics import YOLO
import numpy as np
import supervision as sv
from detector.base import BaseDetector
from utils.logger import setup_logger

logger = setup_logger("detector.pytorch")


class PytorchDetector(BaseDetector):
    
    def __init__(self, model_path: str, img_size: int, conf: float, iou: float):
        logger.info(f"Loading PyTorch model: {model_path}")
        self.model = YOLO(model_path, task='detect')
        self.img_size = img_size
        self.conf = conf
        self.iou = iou

    def predict(self, frame: np.ndarray) -> sv.Detections:
        results = self.model(
            frame,
            imgsz=self.img_size,
            conf=self.conf,
            verbose=False
        )
        return sv.Detections.from_ultralytics(results[0])