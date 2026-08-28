import threading
import time
import cv2

STREAM_FPS = 20.0
STREAM_MAX_WIDTH = 480
JPEG_QUALITY = 75

from src.camera import stream_server as ws_stream_module


def total_viewers() -> int:
    viewers = 0
    for server in ws_stream_module._ACTIVE_SERVERS:
        try:
            viewers += server.client_count()
        except Exception:
            pass
    return viewers


class StreamWorker(threading.Thread):

    def __init__(
            self,
            runtime,
            stream_fps: float = STREAM_FPS,
            max_width: int = STREAM_MAX_WIDTH,
            jpeg_quality: int = JPEG_QUALITY
    ):
        super().__init__()
        self.runtime = runtime
        self.running = True
        self.stream_fps = stream_fps
        self.max_width = max_width
        self.jpeg_quality = jpeg_quality

    def run(self):

        interval = 1.0 / self.stream_fps
        last_frame = None

        while self.running:
            if total_viewers() <= 0:
                time.sleep(0.05)
                continue

            frame = self.runtime.get_annotated_frame()

            if frame is None:
                time.sleep(0.001)
                continue

            if last_frame is frame:
                time.sleep(interval)
                continue
            last_frame = frame

            if self.max_width and frame.shape[1] > self.max_width:
                scale = self.max_width / float(frame.shape[1])
                new_h = int(frame.shape[0] * scale)
                frame = cv2.resize(frame, (self.max_width, new_h),
                                   interpolation=cv2.INTER_AREA)

            ok, jpeg = cv2.imencode('.jpg', frame,
                                    [int(cv2.IMWRITE_JPEG_QUALITY), self.jpeg_quality])

            if not ok:
                return

            self.runtime.set_latest_frame(jpeg.tobytes())
            time.sleep(interval)
