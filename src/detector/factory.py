from pathlib import Path
from typing import Union

import yaml

from src.configs.schema import DetectorConfig
from src.detector.detector import Detector
from src.detector.engine.ultralytics import UltralyticsEngine
from src.detector.engine.fasterrcnn import FasterRCNNEngine
from src.detector.engine.onnx import OnnxEngine


def build_detector(config: Union[str, DetectorConfig] = "src/configs/detector.yaml") -> Detector:

    if isinstance(config, DetectorConfig):
        cfg = config
    else:
        with open(config, "r") as f:
            raw = yaml.safe_load(f)
        cfg = DetectorConfig(**raw)

    model_path = Path("models") / cfg.model

    if not model_path.exists():
        models_dir = Path("models")
        available = []
        if models_dir.is_dir():
            exts = {".pt", ".onnx", ".pth", ".bin", ".h5", ".pb"}
            available = sorted(
                m.name for m in models_dir.iterdir() if m.suffix.lower() in exts
            )
        msg = f"Model not found: {model_path}"
        if available:
            msg += f"\nAvailable models: {', '.join(available)}"
        raise FileNotFoundError(msg)

    if cfg.engine == "fasterrcnn":
        from src.detector.engine.ultralytics import UltralyticsEngine
        engine = FasterRCNNEngine(
            model_path=str(model_path),
            confidence=cfg.confidence,
            iou_threshold=cfg.iou_threshold,
            device=cfg.device,
        )
    elif cfg.engine == "onnx":
        engine = OnnxEngine(
            model_path=str(model_path),
            confidence=cfg.confidence,
            iou_threshold=cfg.iou_threshold,
            img_size=cfg.img_size,
            device=cfg.device,
            model_type=cfg.model_type,
            use_grayscale=cfg.use_grayscale,
        )
    else:
        from src.detector.engine.fasterrcnn import FasterRCNNEngine
        engine= UltralyticsEngine(
            model_path=str(model_path),
            confidence=cfg.confidence,
            iou_threshold=cfg.iou_threshold,
            img_size=cfg.img_size,
            model_type=cfg.model_type,
        )

    detector = Detector(cfg, engine)

    return detector
