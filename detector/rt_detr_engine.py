from ultralytics import YOLO
import numpy as np
import supervision as sv
import onnxruntime as ort
from detector.base import Detector
from utils.logger import setup_logger

logger = setup_logger("rt-detr_engine")

class RTDETREngine(Detector):

    def __init__(self, model_path: str, img_size: int, conf_threshold: float, iou_threshold: float):
        logger.info(f"Loading RT-DETR model from {model_path}")

        self.model = YOLO(model_path)
        self.img_size = img_size
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold

    def predict(self, frame: np.ndarray) -> sv.Detections:
        results = self.model.predict(
            source=frame,
            imgsz=self.img_size,
            conf=self.conf_threshold,
            iou=self.iou_threshold,
            verbose=False
        )

        return sv.Detections.from_ultraytics(results[0])