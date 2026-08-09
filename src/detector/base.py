from abc import ABC, abstractmethod
import numpy as np
import supervision as sv


class BaseDetector(ABC):

    @abstractmethod
    def predict(self, frame: np.ndarray) -> tuple[sv.Detections, float]:
        pass
