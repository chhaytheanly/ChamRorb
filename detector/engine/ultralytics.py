from ultralytics import YOLO
from .base import BaseEngine


class UltralyticsEngine(BaseEngine):

    def __init__(self, model_path, **kwargs):
        self.model = YOLO(model_path)
        self.conf = kwargs.get("confidence", 0.6)
        self.iou = kwargs.get("iou_threshold", 0.45)

    def infer(self, frame):
        r = self.model.predict(frame, conf=self.conf, iou=self.iou, verbose=False)[0]

        if r.boxes is None:
            return [], [], []

        return (
            r.boxes.xyxy.cpu().numpy(),
            r.boxes.conf.cpu().numpy(),
            r.boxes.cls.cpu().numpy(),
        )
