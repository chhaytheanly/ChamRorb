from abc import ABC, abstractmethod
import numpy as np


class BaseEngine(ABC):

    @abstractmethod
    def infer(self, frame: np.ndarray):
        pass

    @property
    def names(self) -> dict:
        return {}