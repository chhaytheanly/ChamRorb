import time

import cv2
import numpy as np
import supervision as sv

from detector.preprocess.preprocess import Preprocessor
from detector.preprocess.postprocess import Postprocessor


class Detector:

    def __init__(self, cfg, engine):

        self.engine = engine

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
