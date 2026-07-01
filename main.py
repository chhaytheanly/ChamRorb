import time
from pathlib import Path

import cv2
import numpy as np
import supervision as sv
import yaml
from camera.realsense import RealSenseCamera
from configs.schema import CounterConfig, DetectorConfig, TrackerConfig
from counter.line import LineCounter
from counter.polygon import PolygonCounter
from counter.zone import ZoneCounter
from detector.factory import build_detector
from trackers.byte_track import ByteTrackWrapper
from utils.fps import FPSCounter
from utils.logger import setup_logger


def load_config(path: str, schema_class):
    with open(path) as f:
        raw = yaml.safe_load(f)
    return schema_class(**raw)


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Jetson Fastener Counter")
    parser.add_argument("--headless", action="store_true", help="Run without GUI")
    parser.add_argument("--conf", type=float, default=None, help="Override confidence")
    parser.add_argument(
        "--zone",
        type=str,
        default=None,
        help="Zone polygon as comma-separated x,y pairs",
    )
    args = parser.parse_args()

    logger = setup_logger("app")
    logger.info("Starting Fastener Edge Application")

    det_cfg = load_config("configs/detector.yaml", DetectorConfig)
    trk_cfg = load_config("configs/tracker.yaml", TrackerConfig)
    cnt_cfg = load_config("configs/counter.yaml", CounterConfig)

    if args.conf is not None:
        det_cfg.confidence = args.conf

    camera = RealSenseCamera("configs/camera.yaml")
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
    else:
        if not cnt_cfg.polygon:
            raise ValueError("Polygon config missing in counter.yaml")
        counter = ZoneCounter("configs/counter.yaml")

    fps_counter = FPSCounter()
    box_annotator = sv.BoxAnnotator()
    label_annotator = sv.LabelAnnotator()

    Path("storage").mkdir(exist_ok=True)

    frame_count = 0
    last_inference_ms = 0.0
    raw_det_count = 0
    filtered_det_count = 0

    logger.info("Inference loop started. Headless=%s", args.headless)
    logger.info("Press 'q' to quit, 'r' to reset count (GUI mode)")

    try:
        while True:
            frame = camera.get_frame()
            if frame is None:
                continue

            fps_counter.update()
            frame_count += 1

            run_inference = frame_count % max(1, det_cfg.infer_every) == 0
            if run_inference:
                t0 = time.perf_counter()
                detections = detector.predict(frame)
                last_inference_ms = (time.perf_counter() - t0) * 1000
                raw_det_count = len(detections)

                tracks = tracker.update(detections)
                filtered_det_count = len(tracks)
            else:
                tracks = sv.Detections.empty()

            delta = counter.update(tracks)
            counter.annotate(frame)

            if len(tracks) > 0:
                frame = box_annotator.annotate(scene=frame, detections=tracks)
                if tracks.tracker_id is not None:
                    labels = [f"ID: {t}" for t in tracks.tracker_id]
                    frame = label_annotator.annotate(scene=frame, detections=tracks, labels=labels)

            total = getattr(counter, "total_count", 0)

            cv2.putText(frame, f"Count: {total}", (20, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 255, 0), 3)
            cv2.putText(frame, f"Infer: {last_inference_ms:.1f} ms", (20, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            cv2.putText(frame, f"FPS: {fps_counter.get_fps():.1f}", (20, 120),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            cv2.putText(frame, f"Det: {raw_det_count}/{filtered_det_count}", (20, 150),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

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
