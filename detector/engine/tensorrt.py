import numpy as np
from ultralytics import YOLO
from .base import BaseEngine


class TensorRTEngine(BaseEngine):

    def __init__(self, model_path: str, **kwargs):
        self.model = YOLO(model_path)
        self.confidence = kwargs.get("confidence", 0.60)
        self.iou_threshold = kwargs.get("iou_threshold", 0.45)

    def infer(self, frame: np.ndarray):

        results = self.model.predict(
            source=frame,
            conf=self.confidence,
            iou=self.iou_threshold,
            verbose=False
        )[0]

        if results.boxes is None:
            return [], [], []

        return (
            results.boxes.xyxy.cpu().numpy(),
            results.boxes.conf.cpu().numpy(),
            results.boxes.cls.cpu().numpy(),
        )