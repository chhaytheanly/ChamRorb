import yaml
import supervision as sv
from configs.schema import TrackerConfig


class ByteTrackWrapper:
    
    def __init__(self, config_path: str = "configs/tracker.yaml"):
        with open(config_path, 'r') as f:
            cfg = TrackerConfig(**yaml.safe_load(f))
            
        self.tracker = sv.ByteTrack(
            track_activation_threshold=cfg.track_activation,
            lost_track_buffer=cfg.lost_track_buffer,
            minimum_matching_threshold=cfg.minimum_matching_threshold,
            frame_rate=cfg.frame_rate,
        )

    def update(self, detections: sv.Detections) -> sv.Detections:
        return self.tracker.update_with_detections(detections)
    
    def update_with_boxes(self, boxes: sv.Detections) -> sv.Detections:
        return self.tracker.update_with_boxes(boxes)