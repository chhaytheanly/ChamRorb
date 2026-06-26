from pydantic import BaseModel, Field
from typing import List, Literal, Optional


class CameraConfig(BaseModel):
    width: int = 1280
    height: int = 720
    fps: int = 30
    auto_exposure: bool = True
    warmup_frames: int = 15


class DetectorConfig(BaseModel):
    backend: Literal["onnx", "pytorch"] = "onnx"
    model: str = "pyfarm_detection_v1"
    task: Literal["detect", "obb"] = "detect"
    confidence: float = Field(ge=0.0, le=1.0, default=0.60)
    img_size: int = 640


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