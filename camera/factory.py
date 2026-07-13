from pathlib import Path

from camera.realsense import RealSenseCamera
from camera.opencv import OpenCVCamera
from camera.mock import MockCamera

def create_camera(source):

    if source == "realsense":
        return RealSenseCamera("configs/camera.yaml")
    
    if source == "webcam":
        return OpenCVCamera(0)
    
    if source == "mock":
        return MockCamera()
    
    if isinstance(source, str):
        return OpenCVCamera(source)
    
    if isinstance(source, int):

        if source.startswith("http://"):
            return OpenCVCamera(source)

        if source.startswith("https://"):
            return OpenCVCamera(source)

        if source.startswith("rtsp://"):
            return OpenCVCamera(source)

        if Path(source).exists():
            return OpenCVCamera(source)
        
    raise ValueError(f"Invalid camera source: {source}")