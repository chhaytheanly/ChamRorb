import yaml

import cv2
import numpy as np
import supervision as sv

from configs.schema import CounterConfig
from counter.base import BaseCounter


class ZoneCounter(BaseCounter):

    def __init__(self, config_path: str = "configs/counter.yaml"):
        with open(config_path) as f:
            cfg = CounterConfig(**yaml.safe_load(f))

        if not cfg.polygon:
            raise ValueError("Polygon config missing in counter.yaml")

        self.zone = np.array(cfg.polygon.points, dtype=np.int32)
        self.min_track_frames = cfg.min_track_frames
        self.thickness = cfg.polygon.thickness

        self.total_count = 0
        self.frame_count = 0
        self.tracked_objects: dict[int, dict] = {}

    def _point_in_zone(self, pt) -> bool:
        return cv2.pointPolygonTest(
            self.zone.astype(np.float32),
            (float(pt[0]), float(pt[1])),
            False,
        ) >= 0

    def update(self, detections: sv.Detections) -> int:
        self.frame_count += 1
        delta = 0
        current_track_ids: set[int] = set()

        if len(detections) > 0:
            for idx in range(len(detections.xyxy)):
                x1, y1, x2, y2 = detections.xyxy[idx]
                track_id = int(detections.tracker_id[idx])
                current_track_ids.add(track_id)

                cx = int((x1 + x2) / 2)
                cy = int((y1 + y2) / 2)
                inside = self._point_in_zone((cx, cy))

                if track_id not in self.tracked_objects:
                    self.tracked_objects[track_id] = {
                        "state": "outside",
                        "first_frame": self.frame_count,
                        "entered_frame": None,
                        "last_seen": self.frame_count,
                    }
                else:
                    self.tracked_objects[track_id]["last_seen"] = self.frame_count

                state = self.tracked_objects[track_id]["state"]

                if state == "outside" and inside:
                    self.tracked_objects[track_id]["state"] = "inside"
                    self.tracked_objects[track_id]["entered_frame"] = self.frame_count
                elif state == "inside" and not inside:
                    entered = self.tracked_objects[track_id].get("entered_frame") or self.frame_count
                    duration = self.frame_count - entered
                    if duration >= self.min_track_frames:
                        self.total_count += 1
                        delta += 1
                        self.tracked_objects[track_id]["state"] = "counted"
                    else:
                        self.tracked_objects[track_id]["state"] = "outside"
                        self.tracked_objects[track_id]["entered_frame"] = None

        for tid in list(self.tracked_objects.keys()):
            missing = self.frame_count - self.tracked_objects[tid].get("last_seen", self.frame_count)
            if tid not in current_track_ids and (
                self.tracked_objects[tid]["state"] == "counted"
                or missing > 30
            ):
                del self.tracked_objects[tid]

        return delta

    def annotate(self, frame: np.ndarray):
        cv2.polylines(frame, [self.zone.reshape((-1, 1, 2))], True, (0, 255, 255), self.thickness)
        cv2.putText(frame, "COUNT ZONE", tuple(self.zone[0]), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        for tid, obj in self.tracked_objects.items():
            if obj["state"] != "counted":
                cv2.putText(
                    frame, obj["state"], (10, 250 + tid * 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1,
                )

    def reset(self):
        self.total_count = 0
        self.tracked_objects.clear()
