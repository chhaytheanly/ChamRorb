import json
from dataclasses import dataclass, asdict
from typing import Optional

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
    sessionId: Optional[str] = None
    gpuTemperature: float = 0.0
    cpuTemperature: float = 0.0
    type: str = "health"

    def to_json(self):
        d = asdict(self)
        if d.get("sessionId") is None:
            del d["sessionId"]
        return json.dumps(d)
