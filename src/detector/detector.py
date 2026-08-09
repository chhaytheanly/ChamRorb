import time

import cv2
import numpy as np
import supervision as sv

from src.detector.preprocess.preprocess import Preprocessor
from src.detector.preprocess.postprocess import Postprocessor


class Detector:

    def __init__(self, cfg, engine):

        self.engine = engine
        self.names = getattr(engine, "names", {})

        self.pre = Preprocessor(
            img_size=cfg.img_size,
            use_grayscale=cfg.use_grayscale,
            use_downscale=cfg.use_downscale,
            enable_tiling=cfg.enable_tiling,
            tile_overlap_ratio=cfg.tile_overlap_ratio,
        )

        self.post = Postprocessor(
            task=cfg.task,
            min_area=cfg.min_area,
            max_aspect=cfg.max_aspect,
        )

        self.img_size = cfg.img_size
        self.infer_width = getattr(cfg, "infer_width", 0)
        self.infer_every = getattr(cfg, "infer_every", 1)

    def apply_patch(self, patch: dict):
        if "img_size" in patch:
            self.img_size = int(patch["img_size"])
            self.engine.set_img_size(self.img_size)
        if "infer_width" in patch:
            self.infer_width = int(patch["infer_width"])
        if "infer_every" in patch:
            self.infer_every = int(patch["infer_every"])

        if "device" in patch:
            self.engine.device = patch["device"]

        if "task" in patch:
            self.post.task = patch["task"]

        if "confidence" in patch:
            self.engine.set_conf(patch["confidence"])
        if "iou_threshold" in patch:
            self.engine.set_iou(patch["iou_threshold"])

        if any(
            k in patch
            for k in ("use_grayscale", "use_downscale", "enable_tiling", "tile_overlap_ratio")
        ):
            self.pre = Preprocessor(
                img_size=self.img_size,
                use_grayscale=patch.get("use_grayscale", self.pre.use_grayscale),
                use_downscale=patch.get("use_downscale", self.pre.use_downscale),
                enable_tiling=patch.get("enable_tiling", self.pre.enable_tiling),
                tile_overlap_ratio=patch.get("tile_overlap_ratio", self.pre.tile_overlap_ratio),
            )

        if any(k in patch for k in ("task", "min_area", "max_aspect")):
            self.post = Postprocessor(
                task=patch.get("task", self.post.task),
                min_area=patch.get("min_area", self.post.min_area),
                max_aspect=patch.get("max_aspect", self.post.max_aspect),
            )

    def predict(self, frame: np.ndarray) -> tuple[sv.Detections, float]:
        scale = 1.0
        if self.infer_width > 0 and frame.shape[1] > self.infer_width:
            scale = self.infer_width / frame.shape[1]
            h = max(1, int(frame.shape[0] * scale))
            frame = cv2.resize(frame, (self.infer_width, h), interpolation=cv2.INTER_AREA)

        frame = self.pre.process(frame)

        t0 = time.perf_counter()
        xyxy, conf, cls = self.engine.infer(frame)
        inference_time_ms = (time.perf_counter() - t0) * 1000

        detections = self.post.process(xyxy, conf, cls)

        if scale != 1.0:
            detections.xyxy = detections.xyxy / scale

        return detections, inference_time_ms
