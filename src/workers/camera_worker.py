import threading
import time

class CameraWorker(threading.Thread):

    def __init__(self, runtime, camera):
        super().__init__()
        self.runtime = runtime
        self.camera = camera
        self.running = True

    def run(self):
        while self.running:
            frame = self.camera.get_frame()
            if frame is None:
                time.sleep(0.0001)
                continue

            if frame is not None:
                self.runtime.set_raw_frame(frame)
                self.runtime.camera_connected = True

            else:
                time.sleep(0.001)