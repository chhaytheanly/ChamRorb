from abc import ABC, abstractmethod
import numpy as np
import supervision as sv


class BaseCounter(ABC):
    
    @abstractmethod
    def update(self, detections: sv.Detections) -> int:
        """
        Update counter with new tracked detections.
        
        Returns:
            Delta count (number of new items counted)
        """
        pass

    @abstractmethod
    def annotate(self, frame: np.ndarray):
        pass

    def reset(self):
        pass