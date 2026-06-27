import yaml
from pathlib import Path
from detector.onnx_engine import ONNXEngine
from detector.rt_detr_engine import RTDETREngine
from detector.tensorrt_engine import TensorRTEngine

def build_detector(config_path: str = "configs/detector.yaml"):
    with open(config_path, 'r') as f:
        cfg = yaml.safe_load(f)

    model_type = cfg.get("model_type", "onnx").lower()
    model_path = cfg.get("model_path")
    img_size = cfg.get("img_size", 640)
    conf_threshold = cfg.get("conf_threshold", 0.5)
    iou_threshold = cfg.get("iou_threshold", 0.5)

    if not model_path:
        raise ValueError("Model path must be specified in the config.")

    if model_type == "onnx":
        return ONNXEngine(model_path=model_path, img_size=img_size, conf_threshold=conf_threshold, iou_threshold=iou_threshold)
    elif model_type == "tensorrt":
        return TensorRTEngine(model_path=model_path, img_size=img_size, conf_threshold=conf_threshold, iou_threshold=iou_threshold)
    elif model_type == "rt-detr":
        return RTDETREngine(model_path=model_path, img_size=img_size, conf_threshold=conf_threshold, iou_threshold=iou_threshold)
    else:
        raise ValueError(f"Unsupported model type: {model_type}. Supported types are: onnx, tensorrt, rt-detr.")