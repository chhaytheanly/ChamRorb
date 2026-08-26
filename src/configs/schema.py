from pydantic import BaseModel, Field
from typing import List, Literal, Optional


class CameraConfig(BaseModel):
    width: int = 1280
    height: int = 720
    fps: int = 30
    auto_exposure: bool = True
    auto_white_balance: bool = True
    exposure: Optional[float] = None
    gain: Optional[float] = None
    warmup_frames: int = 15


class DetectorConfig(BaseModel):
    model: str = "pyfarm_detection_v1.onnx"
    engine: Literal["ultralytics", "fasterrcnn", "onnx"] = "onnx"
    model_type: Literal["auto", "yolo", "rtdetr"] = "auto"
    device: str = "cuda:0"

    task: Literal["detect", "obb"] = "detect"

    confidence: float = Field(default=0.60, ge=0.0, le=1.0)
    iou_threshold: float = Field(default=0.45, ge=0.0, le=1.0)

    img_size: int = 1024
    max_det: int = 300

    infer_width: int = 0
    infer_every: int = 1
    min_area: float = 300
    max_aspect: float = 4.0

    use_grayscale: bool = False
    use_downscale: bool = False

    enable_tiling: bool = False
    tile_overlap_ratio: float = 0.20

    tta_enabled: bool = False
    multi_scale: bool = False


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
    mode: Literal["line", "polygon", "zone"] = "zone"
    min_track_frames: int = 3
    line: Optional[LineConfig] = None
    polygon: Optional[PolygonConfig] = None
