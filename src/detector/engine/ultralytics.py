import torch
from ultralytics import RTDETR, YOLO
from .base import BaseEngine


class UltralyticsEngine(BaseEngine):

    def __init__(self, model_path, **kwargs):
        requested_device = kwargs.get("device", "0" if torch.cuda.is_available() else "cpu")
        if requested_device != "cpu" and not torch.cuda.is_available():
            requested_device = "cpu"
        self.device = requested_device
        model_type = kwargs.get("model_type", "auto")
        if model_type == "auto":
            model_type = "rtdetr" if "rtdetr" in str(model_path).lower() or "rt_detr" in str(model_path).lower() else "yolo"
        self.model = RTDETR(model_path) if model_type == "rtdetr" else YOLO(model_path)
        self.conf = kwargs.get("confidence", 0.6)
        self.iou = kwargs.get("iou_threshold", 0.45)
        self.img_size = kwargs.get("img_size", 0)

    @property
    def names(self) -> dict:
        return dict(getattr(self.model, "names", {}))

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
