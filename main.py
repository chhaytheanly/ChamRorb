import time
from pathlib import Path
from typing import Union

import cv2
import numpy as np
import supervision as sv
import yaml
from configs.schema import CounterConfig, DetectorConfig, TrackerConfig
from counter.line import LineCounter
from counter.polygon import PolygonCounter
from counter.zone import ZoneCounter
from detector.factory import build_detector
from trackers.byte_track import ByteTrackWrapper
from utils.logger import setup_logger
from state.runtime import RuntimeState
from events.publisher import RedisPublisher
from camera.factory import create_camera
from camera.camera_stream import start_stream_server

def load_config(path: str, schema_class):
    with open(path) as f:
        raw = yaml.safe_load(f)
    return schema_class(**raw)


def parse_zone(zone_str: str) -> np.ndarray:
    vals = [int(v) for v in zone_str.split(",")]
    if len(vals) < 6 or len(vals) % 2 != 0:
        raise ValueError("Zone must be at least 3 points as x,y pairs")
    return np.array(vals, dtype=np.int32).reshape((-1, 2))


def point_in_zone(pt, zone: np.ndarray) -> bool:
    return cv2.pointPolygonTest(zone.astype(np.float32), (float(pt[0]), float(pt[1])), False) >= 0


# def create_camera(source: Union[int, str]):
#     if source == "realsense":
#         from camera.realsense import RealSenseCamera
#         return RealSenseCamera("configs/camera.yaml")

def main():
    import argparse

    parser = argparse.ArgumentParser(description="Jetson Fastener Counter")
    parser.add_argument("--headless", action="store_true", help="Run without GUI")
    parser.add_argument("--conf", type=float, default=None, help="Override confidence")
    parser.add_argument("--zone", type=str, default=None,
                        help="Zone polygon as comma-separated x,y pairs (overrides config)")
    parser.add_argument("--source", type=str, default="realsense",
                        help='Camera source: "realsense", "mock", video file path, or webcam index')
    args = parser.parse_args()

    logger = setup_logger("app")
    logger.info("Starting Fastener Edge Application")

    det_cfg = load_config("configs/detector.yaml", DetectorConfig)
    trk_cfg = load_config("configs/tracker.yaml", TrackerConfig)
    cnt_cfg = load_config("configs/counter.yaml", CounterConfig)

    if args.conf is not None:
        det_cfg.confidence = args.conf

    if args.zone is not None:
        zone_override = parse_zone(args.zone)
    else:
        zone_override = None

    source: Union[int, str] = int(args.source) if args.source.isdigit() else args.source
    camera = create_camera(source)
    camera.start()

    detector = build_detector("configs/detector.yaml")
    tracker = ByteTrackWrapper("configs/tracker.yaml")

    if cnt_cfg.mode == "line":
        if not cnt_cfg.line:
            raise ValueError("Line config missing in counter.yaml")
        counter = LineCounter("configs/counter.yaml")
    elif cnt_cfg.mode == "polygon":
        if not cnt_cfg.polygon:
            raise ValueError("Polygon config missing in counter.yaml")
        counter = PolygonCounter("configs/counter.yaml")
    elif cnt_cfg.mode == "zone":
        if not cnt_cfg.polygon:
            raise ValueError("Polygon config missing in counter.yaml")
        counter = ZoneCounter("configs/counter.yaml")
    else:
        raise ValueError(f"Unsupported counter mode: {cnt_cfg.mode}")

    runtime = RuntimeState()
    publisher = RedisPublisher()

    start_stream_server(port=8081)
    
    if hasattr(counter, 'publisher') is False:
        counter.publisher = publisher

    runtime.set_pipeline(detector=detector, tracker=tracker, counter=counter)

    Path("storage").mkdir(exist_ok=True)

    frame_count = 0
    last_inference_ms = 0.0
    raw_det_count = 0
    filtered_det_count = 0
    last_tracks = sv.Detections.empty()

    last_tick = time.perf_counter()
    fps = 0.0

    logger.info("Inference loop started. Headless=%s", args.headless)
    logger.info("Press 'q' to quit, 'r' to reset count (GUI mode)")

    try:
        while True:
            frame = camera.get_frame()
            if frame is None:
                continue

            frame_count += 1
            now = time.perf_counter()
            dt = now - last_tick
            last_tick = now
            if dt > 0:
                current_fps = 1.0 / dt
                fps = current_fps if fps == 0.0 else (fps * 0.9 + current_fps * 0.1)
                
            runtime.fps = fps
            runtime.camera_connected = True
            
            if frame_count % 50 == 0:
                publisher.publish_health(fps=fps, camera_connected=True)

            run_inference = frame_count % max(1, detector.infer_every) == 0
            if run_inference:
                raw_detections, last_inference_ms = detector.predict(frame)
                raw_det_count = len(raw_detections)
                tracks = tracker.update(raw_detections)
                filtered_det_count = len(tracks)
                last_tracks = tracks
            else:
                tracks = last_tracks

            if cnt_cfg.mode == "zone":
                counter.update(tracks)
                counter.annotate(frame, tracks)
                total = getattr(counter, "total_count", 0)
            elif cnt_cfg.mode in ["line", "polygon"]:
                counter.update(tracks)
                counter.annotate(frame)
                total = getattr(counter, "total_count", 0)
            else:
                total = 0

            cv2.putText(frame, f"Count: {total}", (20, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 255, 0), 3)
            cv2.putText(frame, f"Infer: {last_inference_ms:.1f} ms", (20, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            cv2.putText(frame, f"Tracks: {len(tracks)}", (20, 120),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            cv2.putText(frame, f"FPS: {fps:.1f}", (20, 150),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            cv2.putText(frame, f"Det: {raw_det_count}/{filtered_det_count}", (20, 180),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            
            session_text = f"Session: {runtime.session_name}" if runtime.running else "Session: PAUSED"
            cv2.putText(frame, session_text, (20, 210),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

            ret, buffer = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 60])
            if ret:
                runtime.set_latest_frame(buffer.tobytes())

            if not args.headless:
                cv2.imshow("Jetson Fastener Counter", frame)
                key = cv2.waitKey(1) & 0xFF
                if key == ord("q"):
                    break
                elif key == ord("r"):
                    counter.reset()
                    logger.info("Counter reset")
            else:
                if frame_count % 150 == 0:
                    cv2.imwrite("storage/debug_latest.jpg", frame)

    except KeyboardInterrupt:
        logger.info("Interrupted by user.")
    finally:
        camera.stop()
        if not args.headless:
            cv2.destroyAllWindows()
        logger.info("Application shut down.")


if __name__ == "__main__":
    main()
