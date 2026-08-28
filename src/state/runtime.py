import threading
import json
import redis
import logging

logger = logging.getLogger("app")


class RuntimeState:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_state()
        return cls._instance

    def _init_state(self):
        self.active_session_id = None
        self.session_name = None
        self.current_count = 0
        self.fps = 0.0
        self.camera_connected = False
        self.running = False

        self.pipeline = None

        self.lock = threading.Lock()
        self.raw_frame = None
        self.annotated_frame = None
        self.latest_frame = None
        self._stream_event = threading.Event()
        self.redis_host = "localhost"
        self.redis_port = 6379

        self.event_channel = "counter.events"
        self.control_channel = "counter.control"

        self.thread = threading.Thread(
            target=self._listen_to_redis,
            daemon=True
        )
        self.thread.start()

    def _listen_to_redis(self):
        try:
            r = redis.Redis(
                host=self.redis_host,
                port=self.redis_port,
                decode_responses=True
            )

            pubsub = r.pubsub()
            pubsub.subscribe(self.control_channel)

            logger.info("Subscribed to control channel")

            for message in pubsub.listen():
                if message["type"] != "message":
                    continue

                try:
                    data = json.loads(message["data"])
                    event_type = data.get("type")

                    if event_type == "session_started":
                        self._handle_session_start(data)

                    elif event_type == "session_stopped":
                        self._handle_session_stop(data)

                    elif event_type == "config_updated":
                        self._handle_config_update(data)

                except Exception as e:
                    logger.error(f"Bad control message: {e}")

        except Exception as e:
            logger.error(f"Redis subscriber error: {e}")


    def _handle_session_start(self, data):
        with self.lock:
            self.active_session_id = data.get("sessionId")
            self.session_name = data.get("name")
            self.current_count = 0
            self.running = True

        logger.info(
            f"Session started: {self.session_name} ({self.active_session_id})"
        )

    def _handle_session_stop(self, data):
        with self.lock:
            self.running = False
            self.active_session_id = None
            self.session_name = None

        logger.info("Session stopped")

    def set_pipeline(self, detector=None, tracker=None, counter=None):
        self.pipeline = {
            "detector": detector,
            "tracker": tracker,
            "counter": counter,
        }
        logger.info("Pipeline registered for live config updates")

    def _handle_config_update(self, data):
        section = data.get("section")
        patch = data.get("patch") or {}

        if not section or not isinstance(patch, dict):
            logger.error(f"Invalid config_update message: {data}")
            return

        if self.pipeline is None:
            logger.warning("config_update received but no pipeline registered")
            return

        target = self.pipeline.get(section)
        if target is None:
            logger.warning(f"No live object for config section '{section}'")
            return

        try:
            target.apply_patch(patch)
            logger.info(f"Applied live config update to '{section}': {patch}")
        except Exception as e:
            logger.error(f"Failed to apply config update to '{section}': {e}")

    def get_state(self):
        with self.lock:
            return {
                "session_id": self.active_session_id,
                "session_name": self.session_name,
                "count": self.current_count,
                "fps": self.fps,
                "camera_connected": self.camera_connected,
                "running": self.running,
            }
        
    def set_raw_frame(self, frame):
        with self.lock:
            self.raw_frame = frame.copy()

    def get_raw_frame(self):
        with self.lock:

            if self.raw_frame is None:
                return None
            
            return self.raw_frame.copy()
  
    def get_annotated_frame(self):
        with self.lock:
            if self.annotated_frame is None: 
                return None
            return self.annotated_frame
        
    def set_annotated_frame(self, frame):
        with self.lock:
            self.annotated_frame = frame
        
    def set_latest_frame(self, frame_bytes):
        with self.lock:
            self.latest_frame = frame_bytes
        self._stream_event.set()

    def get_latest_frame(self):
        with self.lock:
            return self.latest_frame

    def wait_for_new_stream_frame(self, seen=None, timeout=None):
        if not self._stream_event.wait(timeout):
            return None
        self._stream_event.clear()
        with self.lock:
            frame = self.latest_frame
            if seen is not None and frame is seen:
                return None
            return frame