import json
from dataclasses import dataclass, asdict

@dataclass
class CountEvent:
    sessionId: str
    count: int
    trackId: int
    timestamp: float
    type: str = "count"
    
    def to_json(self):
        return json.dumps(asdict(self))

@dataclass
class HealthEvent:
    fps: float
    camera: bool
    gpuTemperature: float = 0.0
    cpuTemperature: float = 0.0
    type: str = "health"

    def to_json(self):
        return json.dumps(asdict(self))
