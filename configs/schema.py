from pydantic import BaseModel, Field
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional


class CameraConfig(BaseModel):
    width: int = 1280
    height: int = 720
    fps: int = 30
    auto_exposure: bool = True
    warmup_frames: int = 15

class DetectorConfig(BaseModel):
    backend: Literal["onnx", "tensorrt", "rt-detr", "pytorch"] = "onnx"

    model: str = "pyfarm_detection_v1"
    device: str = "cuda:0"

    task: Literal["detect", "obb"] = "detect"

    confidence: float = Field(default=0.60, ge=0.0, le=1.0)
    iou_threshold: float = Field(default=0.45, ge=0.0, le=1.0)

    img_size: int = 1024 # or 640, depending on the model
    max_det: int = 300

    use_grayscale: bool = False
    use_downscale: bool = False

    enable_tiling: bool = False
    tile_overlap_ratio: float = 0.20
    tile_soft_nms: bool = True
    tile_soft_nms_sigma: float = 0.5

    tta_enabled: bool = False
    multi_scale: bool = False
    multi_scale_scales: list[float] = [0.5, 0.75, 1.0, 1.25]
    calibration_temperature: float = 1.0

class TrackerConfig(BaseModel):
    track_activation: float = 0.55
    lost_track_buffer: int = 15
    minimum_matching_threshold: float = 0.70
    frame_rate: int = 30


class LineConfig(BaseModel):
    start: List[int] = Field(min_length=2, max_length=2)
    end: List[int] = Field(min_length=2, max_length=2)
    thickness: int = 3


class PolygonConfig(BaseModel):
    points: List[List[int]]
    thickness: int = 2


class CounterConfig(BaseModel):
    mode: Literal["line", "polygon"] = "line"
    line: Optional[LineConfig] = None
    polygon: Optional[PolygonConfig] = None