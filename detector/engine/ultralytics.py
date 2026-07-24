from ultralytics import YOLO
from .base import BaseEngine
import torch

class UltralyticsEngine(BaseEngine):

    def __init__(self, model_path, **kwargs):
        self.model = YOLO(model_path)
        self.conf = kwargs.get("confidence", 0.6)
        self.iou = kwargs.get("iou_threshold", 0.45)
        self.img_size = kwargs.get("img_size", 0)
        self.device = kwargs.get("device", "0" if torch.cuda.is_available() else "cpu")

    def infer(self, frame):
        kwargs = dict(conf=self.conf, iou=self.iou, verbose=False, device=self.device)
        if self.img_size > 0:
            kwargs["imgsz"] = self.img_size
        r = self.model.predict(frame, **kwargs)[0]

        if r.boxes is None:
            return [], [], []

        return (
            r.boxes.xyxy.cpu().numpy(),
            r.boxes.conf.cpu().numpy(),
            r.boxes.cls.cpu().numpy(),
        )

    def set_conf(self, value: float):
        self.conf = float(value)

    def set_iou(self, value: float):
        self.iou = float(value)

    def set_img_size(self, value: int):
        self.img_size = int(value)
