import numpy as np
import supervision as sv


class Postprocessor:

    def __init__(self, task="detect", min_area=300, max_aspect=4.0):
        self.task = task
        self.min_area = min_area
        self.max_aspect = max_aspect

    def process(self, xyxy, confidence, class_id) -> sv.Detections:
        if len(xyxy) == 0:
            return sv.Detections.empty()

        xyxy = np.asarray(xyxy, dtype=np.float32)
        confidence = np.asarray(confidence, dtype=np.float32)
        class_id = np.asarray(class_id, dtype=np.int32)

        keep = np.ones(len(xyxy), dtype=bool)

        areas = (xyxy[:, 2] - xyxy[:, 0]) * (xyxy[:, 3] - xyxy[:, 1])
        keep &= areas >= self.min_area

        ws = xyxy[:, 2] - xyxy[:, 0]
        hs = xyxy[:, 3] - xyxy[:, 1]
        aspects = np.maximum(ws, hs) / np.maximum(np.minimum(ws, hs), 1.0)
        keep &= aspects <= self.max_aspect

        if not keep.any():
            return sv.Detections.empty()

        return sv.Detections(
            xyxy=xyxy[keep],
            confidence=confidence[keep],
            class_id=class_id[keep],
        )
