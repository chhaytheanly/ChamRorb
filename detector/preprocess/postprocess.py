import numpy as np
import supervision as sv


class Postprocessor:

    def __init__(self, **kwargs):
        pass

    def process(self, xyxy, confidence, class_id) -> sv.Detections:

        if len(xyxy) == 0:
            return sv.Detections.empty()

        xyxy = np.asarray(xyxy, dtype=np.float32)
        confidence = np.asarray(confidence, dtype=np.float32)
        class_id = np.asarray(class_id, dtype=np.int32)

        return sv.Detections(
            xyxy=xyxy,
            confidence=confidence,
            class_id=class_id,
        )