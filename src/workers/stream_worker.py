import threading
import time
import cv2

class StreamWorker(threading.Thread):

    def __init__(
            self,
            runtime
    ):
        
        super().__init__()
        self.runtime = runtime
        self.running = True


    def run(self):

        while self.running:

            frame = self.runtime.get_annotated_frame()

            if frame is None:
                time.sleep(0.0001)
                continue

            ok, jpeg = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])

            if not ok:
                return
            
            else:
                self.runtime.set_latest_frame(jpeg.tobytes())