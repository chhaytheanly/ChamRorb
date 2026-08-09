import yaml
import supervision as sv
import numpy as np
from src.counter.base import BaseCounter
from src.configs.schema import CounterConfig


class LineCounter(BaseCounter):
    
    def __init__(self, config_path: str = "src/configs/counter.yaml"):
        with open(config_path, 'r') as f:
            cfg = CounterConfig(**yaml.safe_load(f))
            
        if not cfg.line:
            raise ValueError("Line configuration missing in counter.yaml")
        
        self._start = sv.Point(*cfg.line.start)
        self._end = sv.Point(*cfg.line.end)

        self.line_zone = sv.LineZone(start=self._start, end=self._end)
        self.annotator = sv.LineZoneAnnotator(
            thickness=cfg.line.thickness,
            text_thickness=2,
            text_scale=0.8,
            color=sv.Color(0, 255, 255)
        )
        self.prev_count = 0

    def update(self, detections: sv.Detections) -> int:
        self.line_zone.trigger(detections=detections)
        current_count = self.line_zone.in_count
        delta = current_count - self.prev_count
        self.prev_count = current_count
        return delta

    def reset(self):
        self.prev_count = 0

    def annotate(self, frame: np.ndarray):
        self.annotator.annotate(frame, self.line_zone)

    def apply_patch(self, patch: dict):
        if "line" in patch:
            line = patch["line"]
            if "start" in line and "end" in line:
                self.line_zone = sv.LineZone(
                    start=sv.Point(*line["start"]),
                    end=sv.Point(*line["end"]),
                )
                self.prev_count = 0
            if "thickness" in line:
                self.annotator = sv.LineZoneAnnotator(
                    thickness=line["thickness"],
                    text_thickness=2,
                    text_scale=0.8,
                    color=sv.Color(0, 255, 255),
                )