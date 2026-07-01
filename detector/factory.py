import yaml
from pathlib import Path

from configs.schema import DetectorConfig
from detector.detector import Detector
from detector.engine.onnx import ONNXEngine
from detector.engine.rt_detr import RTDETREngine
from detector.engine.tensorrt import TensorRTEngine


def build_detector(config_path: str = "configs/detector.yaml"):

    with open(config_path, "r") as f:
        raw = yaml.safe_load(f)

    cfg = DetectorConfig(**raw)

    ext_map = {
        "onnx": ".onnx",
        "rt-detr": ".onnx",
        "tensorrt": ".engine",
    }

    model_path = Path("models") / (cfg.model + ext_map[cfg.backend])

    if not model_path.exists():
        raise FileNotFoundError(model_path)

    engine_kwargs = cfg.model_dump()
    engine_kwargs["model_path"] = str(model_path)

    engine_map = {
        "onnx": ONNXEngine,
        "rt-detr": RTDETREngine,
        "tensorrt": TensorRTEngine,
    }

    engine = engine_map[cfg.backend](**engine_kwargs)

    return Detector(cfg, engine)