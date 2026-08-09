import yaml
import supervision as sv
from src.configs.schema import TrackerConfig


class ByteTrackWrapper:
    
    def __init__(self, config_path: str = "src/configs/tracker.yaml"):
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

    def reset(self):
        if hasattr(self.tracker, "reset"):
            self.tracker.reset()

    def apply_patch(self, patch: dict):
        self.tracker = sv.ByteTrack(
            track_activation_threshold=patch.get(
                "track_activation", self.tracker.track_activation_threshold
            ),
            lost_track_buffer=patch.get(
                "lost_track_buffer", self.tracker.lost_track_buffer
            ),
            minimum_matching_threshold=patch.get(
                "minimum_matching_threshold", self.tracker.minimum_matching_threshold
            ),
            frame_rate=patch.get("frame_rate", self.tracker.frame_rate),
        )