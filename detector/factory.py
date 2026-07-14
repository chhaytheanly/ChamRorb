from pathlib import Path
from typing import Union

import yaml

from configs.schema import DetectorConfig
from detector.detector import Detector
from detector.engine.ultralytics import UltralyticsEngine
from detector.engine.fasterrcnn import FasterRCNNEngine


def build_detector(config: Union[str, DetectorConfig] = "configs/detector.yaml") -> Detector:

    if isinstance(config, DetectorConfig):
        cfg = config
    else:
        with open(config, "r") as f:
            raw = yaml.safe_load(f)
        cfg = DetectorConfig(**raw)

    model_path = Path("models") / cfg.model

    if not model_path.exists():
        raise FileNotFoundError(
            f"Model not found: {model_path}"
        )

    if cfg.engine == "fasterrcnn":
        engine = FasterRCNNEngine(
            model_path=str(model_path),
            confidence=cfg.confidence,
            iou_threshold=cfg.iou_threshold,
            device=cfg.device,
        )
    else:
        engine = UltralyticsEngine(
            model_path=str(model_path),
            confidence=cfg.confidence,
            iou_threshold=cfg.iou_threshold,
            img_size=cfg.img_size,
        )

    detector = Detector(cfg, engine)

    return detector
