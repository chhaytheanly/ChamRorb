import yaml
import supervision as sv
import numpy as np
from src.counter.base import BaseCounter
from src.configs.schema import CounterConfig


class PolygonCounter(BaseCounter):

    def __init__(self, config_path: str = "src/configs/counter.yaml"):
        with open(config_path, 'r') as f:
            cfg = CounterConfig(**yaml.safe_load(f))
            
        if not cfg.polygon:
            raise ValueError("Polygon configuration missing in counter.yaml")
        
        polygon = np.array(cfg.polygon.points, dtype=np.int32)
        self.zone = sv.PolygonZone(polygon=polygon)
        self.annotator = sv.PolygonZoneAnnotator(
            polygon=self.zone.polygon,
            color=sv.Color(0, 255, 255),
            thickness=cfg.polygon.thickness
        )
        self.prev_count = 0

    def update(self, detections: sv.Detections) -> int:
        self.zone.trigger(detections=detections)
        current_count = self.zone.current_count
        delta = current_count - self.prev_count
        self.prev_count = current_count
        return max(0, delta)

    def annotate(self, frame: np.ndarray):
        self.annotator.annotate(frame, self.zone)

    def reset(self):
        self.prev_count = 0
        self.zone.reset()

    def apply_patch(self, patch: dict):
        if "polygon" in patch:
            poly = patch["polygon"]
            if "points" in poly:
                self.zone = sv.PolygonZone(
                    polygon=np.array(poly["points"], dtype=np.int32)
                )
                self.prev_count = 0
            thickness = poly.get("thickness")
            if thickness is not None:
                self.annotator = sv.PolygonZoneAnnotator(
                    polygon=self.zone.polygon,
                    color=sv.Color(0, 255, 255),
                    thickness=int(thickness),
                )