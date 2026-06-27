import cv2
import yaml
import argparse
import supervision as sv
from pathlib import Path
from camera.realsense import RealSenseCamera
from detector.factory import build_detector
from trackers.byte_track import ByteTrackWrapper
from counter.line import LineCounter
from counter.polygon import PolygonCounter
from utils.fps import FPSCounter
from utils.logger import setup_logger
from configs.schema import DetectorConfig, TrackerConfig, CounterConfig


def load_config(path: str, schema_class):
    with open(path) as f:
        raw = yaml.safe_load(f)
    return schema_class(**raw)


def main():
    parser = argparse.ArgumentParser(description="Jetson Fastener Counter")
    parser.add_argument("--headless", action="store_true", help="Run without GUI (for SSH)")
    args = parser.parse_args()

    logger = setup_logger("app")
    logger.info("=== Starting Fastener Edge Application (Phase 1) ===")

    det_cfg = load_config("configs/detector.yaml", DetectorConfig)
    trk_cfg = load_config("configs/tracker.yaml", TrackerConfig)
    cnt_cfg = load_config("configs/counter.yaml", CounterConfig)

    camera = RealSenseCamera("configs/camera.yaml")
    camera.start()

    detector = build_detector("configs/detector.yaml")
    tracker = ByteTrackWrapper("configs/tracker.yaml")

    if cnt_cfg.mode == "line":
        if not cnt_cfg.line:
            raise ValueError("Line config missing in counter.yaml")
        counter = LineCounter("configs/counter.yaml")
    else:
        if not cnt_cfg.polygon:
            raise ValueError("Polygon config missing in counter.yaml")
        counter = PolygonCounter("configs/counter.yaml")

    fps_counter = FPSCounter()
    box_annotator = sv.BoxAnnotator()
    label_annotator = sv.LabelAnnotator()

    Path("storage").mkdir(exist_ok=True)
    
    total_count = 0
    frame_idx = 0
    
    logger.info(f"Starting inference loop... Headless mode: {args.headless}")
    logger.info("Press 'q' to quit (GUI mode only)")

    try:
        while True:
            frame = camera.get_frame()
            if frame is None:
                continue

            fps_counter.update()

            detections = detector.predict(frame)
            tracks = tracker.update(detections)
            
            delta = counter.update(tracks)
            if delta > 0:
                total_count += delta
                logger.info(f"Counted {delta} item(s). Total: {total_count}")

            counter.annotate(frame)
            
            frame = box_annotator.annotate(scene=frame, detections=tracks)
            if tracks.tracker_id is not None:
                labels = [f"ID: {t}" for t in tracks.tracker_id]
                frame = label_annotator.annotate(scene=frame, detections=tracks, labels=labels)

            cv2.putText(
                frame, f"Total: {total_count}", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3
            )
            cv2.putText(
                frame, f"FPS: {fps_counter.get_fps():.1f}", (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2
            )

            if not args.headless:
                cv2.imshow("Jetson Fastener Counter", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            else:

                if frame_idx % 150 == 0:
                    cv2.imwrite("storage/debug_latest.jpg", frame)

            frame_idx += 1

    except KeyboardInterrupt:
        logger.info("Interrupted by user.")
    finally:
        camera.stop()
        if not args.headless:
            cv2.destroyAllWindows()
        logger.info("Application shut down cleanly.")


if __name__ == "__main__":
    main()