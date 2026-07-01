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

        self.post = Postprocessor()

    def predict(self, frame: np.ndarray) -> sv.Detections:

        frame = self.pre.process(frame)

        xyxy, conf, cls = self.engine.infer(frame)

        return self.post.process(xyxy, conf, cls)