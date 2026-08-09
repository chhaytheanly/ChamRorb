from typing import Optional
import numpy as np
import pyrealsense2 as rs
import yaml

from src.configs.schema import CameraConfig
from src.utils.logger import setup_logger

logger = setup_logger("camera")


def set_sensor_option( sensor: rs.sensor, option: rs.option, value: float | bool ) -> None:
    if not sensor.supports(option):
        return
    try:
        sensor.set_option(option, float(value))
    except RuntimeError as exc:
        logger.warning("Camera option skipped: %s=%s (%s)", option, value, exc)


class RealSenseCamera:
    def __init__(self, config_path: str = "src/configs/camera.yaml"):
        with open(config_path) as f:
            self.cfg = CameraConfig(**yaml.safe_load(f))

        self.pipeline = rs.pipeline()
        self.config = rs.config()

        self.config.enable_stream(
            rs.stream.color,
            self.cfg.width,
            self.cfg.height,
            rs.format.bgr8,
            self.cfg.fps,
        )

        self.running = False  

    def _configure_color_sensor(self, profile: rs.pipeline_profile) -> None:
        device = profile.get_device()
        color_sensor = None

        for sensor in device.query_sensors():
            name = sensor.get_info(rs.camera_info.name).lower()
            if "rgb" in name:
                color_sensor = sensor
                break

        if color_sensor is None:
            return

        set_sensor_option(color_sensor, rs.option.enable_auto_exposure, self.cfg.auto_exposure)
        set_sensor_option(color_sensor, rs.option.enable_auto_white_balance, self.cfg.auto_white_balance)

        if not self.cfg.auto_exposure and self.cfg.exposure is not None:
            set_sensor_option(color_sensor, rs.option.exposure, self.cfg.exposure)
        if self.cfg.gain is not None:
            set_sensor_option(color_sensor, rs.option.gain, self.cfg.gain)

    def start(self) -> None:
        logger.info(
            "Starting RealSense @ %dx%d %dfps",
            self.cfg.width,
            self.cfg.height,
            self.cfg.fps,
        )

        try:
            profile = self.pipeline.start(self.config)
        except RuntimeError as exc:
            logger.error("Failed to start camera: %s", exc)
            raise

        self._configure_color_sensor(profile)

        logger.info("Warming up camera (%d frames)", self.cfg.warmup_frames)
        for _ in range(max(0, self.cfg.warmup_frames)):
            try:
                self.pipeline.wait_for_frames()
            except RuntimeError:
                logger.warning("Warmup frame timeout")
                break

        self.running = True
        logger.info("Camera warmed up and streaming.")

    def get_frame(self) -> Optional[np.ndarray]:
        if not self.running:
            return None

        try:
            frameset = self.pipeline.wait_for_frames(timeout_ms=5000)
        except RuntimeError:
            logger.warning("Frame timeout - camera may be disconnected.")
            return None

        while True:
            try:
                new_frameset = self.pipeline.poll_for_frames()
            except RuntimeError:
                break
            if not new_frameset:
                break
            frameset = new_frameset

        color_frame = frameset.get_color_frame()
        if not color_frame:
            return None

        return np.asanyarray(color_frame.get_data())

    def stop(self) -> None:
        """Stop the camera pipeline cleanly."""
        if not self.running:
            return
        self.running = False
        try:
            self.pipeline.stop()
        except RuntimeError:
            pass
        logger.info("Camera stopped.")