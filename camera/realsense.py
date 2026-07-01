import pyrealsense2 as rs
import numpy as np
import yaml
from typing import Optional
from utils.logger import setup_logger
from configs.schema import CameraConfig

logger = setup_logger("camera")

class RealSenseCamera:
    def __init__(self, config_path: str = "configs/camera.yaml"):
        with open(config_path, 'r') as f:
            self.cfg = CameraConfig(**yaml.safe_load(f))
        
        self.pipeline = rs.pipeline()
        self.config = rs.config()
        self.config.enable_stream(
            rs.stream.color,
            self.cfg.width,
            self.cfg.height,
            rs.format.bgr8,
            self.cfg.fps
        )

    def start(self):
        logger.info(
            f"Starting RealSense D455 @ {self.cfg.width}x{self.cfg.height} "
            f"{self.cfg.fps}fps"
        )
        self.pipeline.start(self.config)

        for _ in range(self.cfg.warmup_frames):
            self.pipeline.wait_for_frames()
        
        logger.info("Camera warmed up and streaming.")

    def get_frame(self) -> Optional[np.ndarray]:
        try:
            frameset = self.pipeline.wait_for_frames(timeout_ms=5000)
        except RuntimeError:
            logger.warning("Frame timeout! Camera might be disconnected or lagging.")
            return None

        while True:
            try:
                newer_frameset = self.pipeline.poll_for_frames()
                frameset = newer_frameset
            except RuntimeError:
                break

        color_frame = frameset.get_color_frame()
        if not color_frame:
            return None
            
        return np.asanyarray(color_frame.get_data())

    def stop(self):
        self.pipeline.stop()
        logger.info("Camera stopped.")