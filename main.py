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
from detector.factory import build_detector
from trackers.byte_track import ByteTrackWrapper
from utils.logger import setup_logger
from utils.fps import FPSCounter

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


def create_camera(source: Union[int, str]):
    if source == "realsense":
        from camera.realsense import RealSenseCamera
        return RealSenseCamera("configs/camera.yaml")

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

    Path("storage").mkdir(exist_ok=True)

    frame_count = 0
    last_inference_ms = 0.0
    raw_det_count = 0
    filtered_det_count = 0
    last_tracks = sv.Detections.empty()

    total_count = 0
    tracked_objects: dict[int, dict] = {}
    last_tick = time.perf_counter()
    fps = 0.0

    if cnt_cfg.mode == "zone":
        if not cnt_cfg.polygon:
            raise ValueError("Polygon config missing in counter.yaml")
        zone = zone_override if zone_override is not None else np.array(cnt_cfg.polygon.points, dtype=np.int32)
        min_track_frames = cnt_cfg.min_track_frames
        logger.info("Zone counter mode | zone=%s min_track_frames=%d", zone.tolist(), min_track_frames)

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

            run_inference = frame_count % max(1, det_cfg.infer_every) == 0
            if run_inference:
                detections, last_inference_ms = detector.predict(frame)
                raw_det_count = len(detections)
                tracks = tracker.update(detections)
                filtered_det_count = len(tracks)
                last_tracks = tracks
            else:
                tracks = last_tracks

            if cnt_cfg.mode == "line" or cnt_cfg.mode == "polygon":
                counter.update(tracks)
                counter.annotate(frame)
                total = getattr(counter, "total_count", 0)
            else:
                cv2.polylines(frame, [zone.reshape((-1, 1, 2))], True, (0, 255, 255), 2)
                cv2.putText(frame, "COUNT ZONE", tuple(zone[0]),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

                current_track_ids: set[int] = set()

                if len(tracks) > 0:
                    for idx in range(len(tracks.xyxy)):
                        x1, y1, x2, y2 = tracks.xyxy[idx]
                        track_id = int(tracks.tracker_id[idx])
                        current_track_ids.add(track_id)

                        cx = int((x1 + x2) / 2)
                        cy = int((y1 + y2) / 2)
                        inside_zone = point_in_zone((cx, cy), zone)

                        if track_id not in tracked_objects:
                            tracked_objects[track_id] = {
                                "state": "outside",
                                "first_frame": frame_count,
                                "entered_frame": None,
                                "last_seen": frame_count,
                            }
                        else:
                            tracked_objects[track_id]["last_seen"] = frame_count

                        state = tracked_objects[track_id]["state"]

                        if state == "outside" and inside_zone:
                            tracked_objects[track_id]["state"] = "inside"
                            tracked_objects[track_id]["entered_frame"] = frame_count
                        elif state == "inside" and not inside_zone:
                            entered_frame = tracked_objects[track_id].get("entered_frame") or frame_count
                            duration = frame_count - entered_frame
                            if duration >= min_track_frames:
                                total_count += 1
                                tracked_objects[track_id]["state"] = "counted"
                                logger.info("COUNTED Track=%d Total=%d Duration=%d", track_id, total_count, duration)
                            else:
                                tracked_objects[track_id]["state"] = "outside"
                                tracked_objects[track_id]["entered_frame"] = None

                        cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)

                        center_color = (0, 255, 0) if inside_zone else (0, 0, 255)
                        cv2.circle(frame, (cx, cy), 5, center_color, -1)
                        cv2.putText(frame, f"ID:{track_id}", (int(x1), int(y1) - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                        cv2.putText(frame, tracked_objects[track_id]["state"], (cx - 20, cy + 20),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, center_color, 2)

                for tid in list(tracked_objects.keys()):
                    missing = frame_count - tracked_objects[tid].get("last_seen", frame_count)
                    if tid not in current_track_ids and (
                        tracked_objects[tid]["state"] == "counted"
                        or missing > trk_cfg.lost_track_buffer * 2
                    ):
                        del tracked_objects[tid]

                total = total_count

            cv2.putText(frame, f"Count: {total}", (20, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 255, 0), 3)
            cv2.putText(frame, f"Infer: {last_inference_ms:.1f} ms", (20, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            cv2.putText(frame, f"Tracks: {len(current_track_ids) if cnt_cfg.mode == 'zone' and len(tracks) > 0 else 0}", (20, 120),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            cv2.putText(frame, f"FPS: {fps:.1f}", (20, 150),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            cv2.putText(frame, f"Det: {raw_det_count}/{filtered_det_count}", (20, 180),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

            if not args.headless:
                cv2.imshow("Jetson Fastener Counter", frame)
                key = cv2.waitKey(1) & 0xFF
                if key == ord("q"):
                    break
                elif key == ord("r"):
                    total_count = 0
                    tracked_objects.clear()
                    if cnt_cfg.mode != "zone":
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
