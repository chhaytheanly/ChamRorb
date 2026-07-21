from pathlib import Path
from typing import Union
from camera.realsense import RealSenseCamera
from camera.opencv import OpenCVCamera
from camera.mock import MockCamera

def create_camera(source: Union[str, int]):

    if source == "realsense":
        return RealSenseCamera("configs/camera.yaml")
    
    if source == "webcam":
        return OpenCVCamera(0)
    
    if source == "mock":
        return MockCamera()
    
    if isinstance(source, str):
        return OpenCVCamera(source)
    
    if isinstance(source, int):
        return OpenCVCamera(source)

    if isinstance(source, str) and source.startswith(("http://", "https://", "rtsp://")):
        return OpenCVCamera(source)
        
    raise ValueError(f"Invalid camera source: {source}")
