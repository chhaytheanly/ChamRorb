import redis
import logging
from typing import Optional
from src.events.schemas import CountEvent, HealthEvent

logger = logging.getLogger("app")

class RedisPublisher:
    def __init__(self, host='localhost', port=6379, channel='counter.events'):
        self.channel = channel
        try:
            self.redis_client = redis.Redis(host=host, port=port, decode_responses=True)
            self.redis_client.ping()
            logger.info("Connected to Redis publisher.")
        except redis.ConnectionError:
            logger.error("Could not connect to Redis publisher.")
            self.redis_client = None

    def publish_count(self, session_id: str, count: int, track_id: int, timestamp: float):
        if self.redis_client and session_id:
            event = CountEvent(sessionId=session_id, count=count, trackId=track_id, timestamp=timestamp)
            self.redis_client.publish(self.channel, event.to_json())

    def publish_health(self, fps: float, camera_connected: bool, session_id: Optional[str] = None):
        if self.redis_client:
            event = HealthEvent(fps=fps, camera=camera_connected, sessionId=session_id)
            self.redis_client.publish(self.channel, event.to_json())
