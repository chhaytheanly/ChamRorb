import threading
import time
import cv2
import supervision as sv

class InferenceWorker(threading.Thread):

    def __init__(
            self,
            runtime,
            detector,
            tracker,
            counter,
            publisher,
            counter_cfg
    ):
        
        super().__init__()
        self.runtime = runtime
        self.detector = detector
        self.tracker = tracker
        self.counter = counter
        self.publisher = publisher
        self.counter_cfg = counter_cfg
        self.running = True

        self.last_tracks = sv.Detections.empty()
        self.frame_count = 0

    def run(self):

        while self.running:

            frame = self.runtime.get_raw_frame()

            if frame is None:
                time.sleep(0.0001)
                continue

            self.frame_count += 1

            raw_detections, infer_ms = self.detector.predict(frame)

            tracks = self.tracker.update(raw_detections)

            if self.counter_cfg.mode == "zone":
                self.counter.update(tracks)
                self.counter.annotate(frame, tracks)

            else: 

                self.counter.update(tracks)
                self.counter.annotate(frame)

            total = getattr(self.counter, "total_count", 0)

            cv2.putText(frame,f"Total Count: {total}",(10, 30),cv2.FONT_HERSHEY_SIMPLEX,1,(0, 255, 0),2)
            cv2.putText(frame,f"Inference Time: {infer_ms:.1f} ms",(10, 60),cv2.FONT_HERSHEY_SIMPLEX,0.7,(255, 255, 0),2)

            self.runtime.set_annotated_frame(frame)