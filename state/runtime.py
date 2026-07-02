import threading
import json
import redis
import logging

logger = logging.getLogger("app")

class RuntimeState:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RuntimeState, cls).__new__(cls)
            cls._instance._init_state()
        return cls._instance

    def _init_state(self):
        self.active_session_id = None
        self.session_name = None
        self.current_count = 0
        self.fps = 0.0
        self.camera_connected = False
        self.running = False
        
        # Start Redis Subscriber Thread
        self.redis_host = 'localhost'
        self.redis_port = 6379
        self.channel = 'counter.events'
        
        self.thread = threading.Thread(target=self._listen_to_redis, daemon=True)
        self.thread.start()

    def _listen_to_redis(self):
        try:
            r = redis.Redis(host=self.redis_host, port=self.redis_port, decode_responses=True)
            pubsub = r.pubsub()
            pubsub.subscribe(self.channel)
            logger.info(f"Subscribed to {self.channel} for session commands.")
            
            for message in pubsub.listen():
                if message['type'] == 'message':
                    data = json.loads(message['data'])
                    event_type = data.get('type')
                    
                    if event_type == 'session_started':
                        self.active_session_id = data.get('sessionId')
                        self.session_name = data.get('name')
                        self.current_count = 0  # Reset for new session
                        self.running = True
                        logger.info(f"Started session {self.session_name} ({self.active_session_id})")
                        
                    elif event_type == 'session_stopped':
                        logger.info(f"Stopped session {self.session_name}")
                        self.active_session_id = None
                        self.session_name = None
                        self.running = False

        except Exception as e:
            logger.error(f"Redis subscriber error: {e}")
