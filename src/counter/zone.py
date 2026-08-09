import yaml
import time
import cv2
import numpy as np
import supervision as sv
from src.state.runtime import RuntimeState
from src.configs.schema import CounterConfig, CameraConfig
from src.counter.base import BaseCounter


class ZoneCounter(BaseCounter):

    def __init__(self, config_path: str = "src/configs/counter.yaml", camera_config_path: str = "src/configs/camera.yaml"):
        with open(config_path) as f:
            cfg = CounterConfig(**yaml.safe_load(f))
            
        with open(camera_config_path) as f:
            camera_cfg = CameraConfig(**yaml.safe_load(f))

        if not cfg.polygon:
            raise ValueError("Polygon config missing in counter.yaml")

        self.base_width = 1280.0
        self.base_height = 720.0
        self.scale_x = camera_cfg.width / self.base_width
        self.scale_y = camera_cfg.height / self.base_height

        scaled_points = [
            [int(x * self.scale_x), int(y * self.scale_y)] 
            for x, y in cfg.polygon.points
        ]
        self.zone = np.array(scaled_points, dtype=np.int32)
        self.min_track_frames = cfg.min_track_frames
        self.thickness = cfg.polygon.thickness

        self.total_count = 0
        self.frame_count = 0
        self.tracked_objects: dict[int, dict] = {}
        self.names: dict = {}

    def _point_in_zone(self, pt) -> bool:
        return cv2.pointPolygonTest(
            self.zone.astype(np.float32),
            (float(pt[0]), float(pt[1])),
            False,
        ) >= 0

    def _class_name(self, class_id: int) -> str:
        return str(self.names.get(class_id, f"class{class_id}"))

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

                class_name = self._class_name(int(detections.class_id[idx])) if detections.class_id is not None else ""

                if track_id not in self.tracked_objects:
                    self.tracked_objects[track_id] = {
                        "state": "outside",
                        "first_frame": self.frame_count,
                        "entered_frame": None,
                        "last_seen": self.frame_count,
                        "inside_zone": inside,
                        "cx": cx,
                        "cy": cy,
                        "x1": int(x1), "y1": int(y1), "x2": int(x2), "y2": int(y2),
                        "class_name": class_name,
                    }
                else:
                    self.tracked_objects[track_id]["last_seen"] = self.frame_count
                    self.tracked_objects[track_id]["inside_zone"] = inside
                    self.tracked_objects[track_id]["cx"] = cx
                    self.tracked_objects[track_id]["cy"] = cy
                    self.tracked_objects[track_id]["x1"] = int(x1)
                    self.tracked_objects[track_id]["y1"] = int(y1)
                    self.tracked_objects[track_id]["x2"] = int(x2)
                    self.tracked_objects[track_id]["y2"] = int(y2)

                state = self.tracked_objects[track_id]["state"]

                if state == "outside" and inside:
                    self.tracked_objects[track_id]["state"] = "inside"
                    self.tracked_objects[track_id]["entered_frame"] = self.frame_count
                elif state == "inside" and not inside:
                    entered = self.tracked_objects[track_id].get("entered_frame") or self.frame_count
                    duration = self.frame_count - entered
                    if duration >= self.min_track_frames:
                        state_mgr = RuntimeState()
                        if state_mgr.running and state_mgr.active_session_id:
                            self.total_count += 1
                            delta += 1
                            self.tracked_objects[track_id]["state"] = "counted"
                            
                            if hasattr(self, 'publisher') and self.publisher:
                                self.publisher.publish_count(
                                    session_id=state_mgr.active_session_id,
                                    count=1,
                                    track_id=track_id,
                                    timestamp=time.time()
                                )
                        else:
                            self.tracked_objects[track_id]["state"] = "outside"
                            self.tracked_objects[track_id]["entered_frame"] = None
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

    def annotate(self, frame: np.ndarray, tracks: sv.Detections = None):
        cv2.polylines(frame, [self.zone.reshape((-1, 1, 2))], True, (0, 255, 255), self.thickness)
        cv2.putText(frame, "COUNT ZONE", tuple(self.zone[0]), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        if tracks is not None:
            if len(tracks) > 0:
                for idx in range(len(tracks.xyxy)):
                    x1, y1, x2, y2 = tracks.xyxy[idx]
                    cx = int((x1 + x2) / 2)
                    cy = int((y1 + y2) / 2)
                    inside = self._point_in_zone((cx, cy))
                    center_color = (0, 255, 0) if inside else (0, 0, 255)
                    track_id = int(tracks.tracker_id[idx]) if tracks.tracker_id is not None else -1

                    cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                    cv2.circle(frame, (cx, cy), 5, center_color, -1)
                    if track_id >= 0:
                        class_name = self._class_name(int(tracks.class_id[idx])) if tracks.class_id is not None else ""
                        cv2.putText(frame, f"ID:{track_id} {class_name}", (int(x1), int(y1) - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                    state = self.tracked_objects.get(track_id, {}).get("state", "unknown") if track_id >= 0 else ""
                    cv2.putText(frame, state, (cx - 20, cy + 20),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, center_color, 2)
        else:
            for tid, obj in self.tracked_objects.items():
                x1, y1, x2, y2 = obj["x1"], obj["y1"], obj["x2"], obj["y2"]
                cx, cy = obj["cx"], obj["cy"]
                inside = obj["inside_zone"]
                state = obj["state"]
                center_color = (0, 255, 0) if inside else (0, 0, 255)

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.circle(frame, (cx, cy), 5, center_color, -1)
                class_name = obj.get("class_name", "")
                cv2.putText(frame, f"ID:{tid} {class_name}", (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                cv2.putText(frame, state, (cx - 20, cy + 20),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, center_color, 2)

    def reset(self):
        self.total_count = 0

    def apply_patch(self, patch: dict):
        if "min_track_frames" in patch:
            self.min_track_frames = int(patch["min_track_frames"])
        if "thickness" in patch:
            self.thickness = int(patch["thickness"])
        if "polygon" in patch and "points" in patch["polygon"]:
            scaled_points = [
                [int(x * self.scale_x), int(y * self.scale_y)] 
                for x, y in patch["polygon"]["points"]
            ]
            self.zone = np.array(scaled_points, dtype=np.int32)
