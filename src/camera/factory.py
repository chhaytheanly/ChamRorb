from pathlib import Path
from typing import Union
from src.camera.realsense import RealSenseCamera
from src.camera.opencv import OpenCVCamera
from src.camera.mock import MockCamera
from src.camera.rtsp import RTSPCamera

def create_camera(source: Union[str, int]):

    if source == "realsense":
        return RealSenseCamera("src/configs/camera.yaml")
    
    if source == "webcam":
        return OpenCVCamera(0)
    
    if source == "mock":
        return MockCamera()

    if isinstance(source, str) and source.startswith(("http://", "https://")):
        return OpenCVCamera(source)

    if isinstance(source, str) and source.startswith("rtsp://"):
        return RTSPCamera(source)
        
    if isinstance(source, str):
        return OpenCVCamera(source)
    
    if isinstance(source, int):
        return OpenCVCamera(source)
        
    raise ValueError(f"Invalid camera source: {source}")
