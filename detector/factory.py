import yaml
from pathlib import Path

from configs.schema import DetectorConfig
from detector.detector import Detector
from detector.engine.ultralytics import UltralyticsEngine


def build_detector(config_path: str = "configs/detector.yaml"):

    with open(config_path, "r") as f:
        raw = yaml.safe_load(f)

    cfg = DetectorConfig(**raw)

    model_path = Path("models") / cfg.model

    if not model_path.exists():
        raise FileNotFoundError(model_path)

    engine = UltralyticsEngine(
        model_path=str(model_path),
        confidence=cfg.confidence,
        iou_threshold=cfg.iou_threshold,
    )

    return Detector(cfg, engine)
