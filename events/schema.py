import json
from dataclasses import dataclass
from typing import Optional

@dataclass
class CountEvent:
    sessionId: str
    count: int
    trackId: int
    timestamp: float
    type: str = "count"

    def to_json(self) -> dict:
        return json.dumps(self)

@dataclass
class HealthEvent:
    fps: float
    camera: bool
    gpuTemperature: float
    cpuTemperature: float
    type: str = "health"

    def to_json(self) -> dict:
        return json.dumps(self) 