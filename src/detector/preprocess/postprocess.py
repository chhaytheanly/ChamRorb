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

    def decode(self, output: np.ndarray) -> tuple:
        pred = output[0]
        if pred.ndim == 3:
            pred = pred[0]
        if pred.ndim != 2 or pred.shape[0] < 2:
            return self._empty()

        if pred.shape[0] < pred.shape[1]:
            pred = pred.T

        boxes_xywh = pred[:, :4]
        cls_scores = pred[:, 4:]

        if cls_scores.shape[1] == 1:
            confs = cls_scores[:, 0]
            labels = np.zeros(cls_scores.shape[0], dtype=np.int64)
        else:
            scores = cls_scores
            labels = np.argmax(scores, axis=1)
            confs = scores[np.arange(scores.shape[0]), labels]

        mask = confs >= self.conf
        boxes_xywh = boxes_xywh[mask]
        confs = confs[mask]
        labels = labels[mask]

        if boxes_xywh.shape[0] == 0:
            return (
                np.zeros((0, 4), dtype=np.float32),
                np.zeros((0,), dtype=np.float32),
                np.zeros((0,), dtype=np.int64),
            )

        cx, cy, w, h = boxes_xywh[:, 0], boxes_xywh[:, 1], boxes_xywh[:, 2], boxes_xywh[:, 3]
        xyxy = np.stack([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], axis=1).astype(np.float32)

        xywh = np.column_stack(
            (xyxy[:, 0], xyxy[:, 1], xyxy[:, 2] - xyxy[:, 0], xyxy[:, 3] - xyxy[:, 1])
        )
        keep = []
        for class_id in np.unique(labels):
            class_indices = np.flatnonzero(labels == class_id)
            class_keep = cv2.dnn.NMSBoxes(
                bboxes=xywh[class_indices].tolist(),
                scores=confs[class_indices].astype(np.float32).tolist(),
                score_threshold=float(self.conf),
                nms_threshold=float(self.iou),
            )
            if len(class_keep) > 0:
                keep.extend(class_indices[np.asarray(class_keep).flatten()].tolist())

        if keep:
            keep = np.asarray(keep, dtype=np.int64)
            xyxy = xyxy[keep]
            confs = confs[keep]
            labels = labels[keep]

        if xyxy.shape[0] > self.max_det:
            order = np.argsort(-confs)[: self.max_det]
            xyxy = xyxy[order]
            confs = confs[order]
            labels = labels[order]

        return xyxy, confs.astype(np.float32), labels.astype(np.int64)

    def decode_end2end(self, output: np.ndarray) -> tuple:
        pred = output[0]
        if pred.ndim == 3:
            pred = pred[0]

        if pred.ndim != 2 or pred.shape[1] < 6:
            return self._empty()

        if pred.shape[0] in (6, 7) and pred.shape[1] not in (6, 7):
            pred = pred.T

        xyxy = pred[:, :4].astype(np.float32)
        confs = pred[:, 4].astype(np.float32)
        labels = pred[:, 5].astype(np.int64) if pred.shape[1] > 5 else np.zeros(pred.shape[0], dtype=np.int64)

        mask = confs >= self.conf
        xyxy, confs, labels = xyxy[mask], confs[mask], labels[mask]

        if xyxy.shape[0] == 0:
            return (
                np.zeros((0, 4), dtype=np.float32),
                np.zeros((0,), dtype=np.float32),
                np.zeros((0,), dtype=np.int64),
            )

        if xyxy.shape[0] > self.max_det:
            order = np.argsort(-confs)[: self.max_det]
            xyxy, confs, labels = xyxy[order], confs[order], labels[order]

        return xyxy, confs.astype(np.float32), labels.astype(np.int64)

    def decode_rtdetr(self, output: np.ndarray, input_w: int, input_h: int) -> tuple:
        pred = output[0]
        if pred.ndim == 3:
            pred = pred[0]
        if pred.ndim != 2 or pred.shape[1] < 6:
            return self._empty()

        cx, cy, width, height = pred[:, :4].T
        xyxy = np.stack(
            [
                (cx - width / 2) * input_w,
                (cy - height / 2) * input_h,
                (cx + width / 2) * input_w,
                (cy + height / 2) * input_h,
            ],
            axis=1,
        ).astype(np.float32)
        confs = pred[:, 4].astype(np.float32)
        labels = pred[:, 5].astype(np.int64)

        mask = confs >= self.conf
        xyxy, confs, labels = xyxy[mask], confs[mask], labels[mask]
        if xyxy.shape[0] > self.max_det:
            order = np.argsort(-confs)[: self.max_det]
            xyxy, confs, labels = xyxy[order], confs[order], labels[order]
        return xyxy, confs, labels