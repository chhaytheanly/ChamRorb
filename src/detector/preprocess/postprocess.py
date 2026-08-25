import numpy as np
import supervision as sv
import cv2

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

class OnnxPostprocessor:
    def __init__(self, conf: float, iou: float, max_det: int):
        self.conf = conf
        self.iou = iou
        self.max_det = max_det

    @staticmethod
    def _sigmoid(x: np.ndarray) -> np.ndarray:
        return 1.0 / (1.0 + np.exp(-np.clip(x, -500, 500)))

    def decode(self, output: np.ndarray) -> tuple:
        pred = np.squeeze(output)
        if pred.ndim == 1:
            return self._empty()
        
        if pred.shape[0] < pred.shape[1] and pred.shape[0] < 300:
            pred = pred.T
        is_end2end = False
        if pred.shape[1] <= 10:
            last_col = pred[:, -1]
            if np.all(last_col == np.floor(last_col)):
                is_end2end = True

        if is_end2end:
            return self._process_end2end(pred)
        else:
            return self._process_raw(pred)

    def _process_raw(self, pred: np.ndarray) -> tuple:
        boxes_xywh = pred[:, :4]
        cls_scores = pred[:, 4:]

        if cls_scores.shape[1] == 1:
            confs = self._sigmoid(cls_scores[:, 0])
            labels = np.zeros(cls_scores.shape[0], dtype=np.int64)
        else:
            scores = self._sigmoid(cls_scores)
            labels = np.argmax(scores, axis=1)
            confs = scores[np.arange(scores.shape[0]), labels]

        mask = confs >= self.conf
        boxes_xywh, confs, labels = boxes_xywh[mask], confs[mask], labels[mask]

        if boxes_xywh.shape[0] == 0:
            return self._empty()

        cx, cy, w, h = boxes_xywh[:, 0], boxes_xywh[:, 1], boxes_xywh[:, 2], boxes_xywh[:, 3]
        xyxy = np.stack([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], axis=1).astype(np.float32)

        return self._apply_nms_and_limit(xyxy, confs, labels)

    def _process_end2end(self, pred: np.ndarray) -> tuple:
        xyxy = pred[:, :4].astype(np.float32)
        confs = pred[:, 4].astype(np.float32)  # NO SIGMOID! Already probabilities
        labels = pred[:, 5].astype(np.int64) if pred.shape[1] > 5 else np.zeros(pred.shape[0], dtype=np.int64)

        mask = confs >= self.conf
        xyxy, confs, labels = xyxy[mask], confs[mask], labels[mask]

        if xyxy.shape[0] == 0:
            return self._empty()

        return self._apply_nms_and_limit(xyxy, confs, labels)

    def _apply_nms_and_limit(self, xyxy, confs, labels):
        keep = cv2.dnn.NMSBoxes(
            bboxes=xyxy,
            scores=confs.astype(np.float32),
            score_threshold=float(self.conf),
            nms_threshold=float(self.iou),
        )
        
        if len(keep) > 0:
            keep = np.asarray(keep).flatten()
            xyxy, confs, labels = xyxy[keep], confs[keep], labels[keep]

        if xyxy.shape[0] > self.max_det:
            order = np.argsort(-confs)[: self.max_det]
            xyxy, confs, labels = xyxy[order], confs[order], labels[order]

        return xyxy, confs.astype(np.float32), labels.astype(np.int64)

    def _empty(self):
        return (
            np.zeros((0, 4), dtype=np.float32),
            np.zeros((0,), dtype=np.float32),
            np.zeros((0,), dtype=np.int64),
        )