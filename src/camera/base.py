from abc import ABC, abstractmethod
from typing import Optional
import numpy as np

class Camera(ABC):

    @abstractmethod
    def start(self) -> None:
        ...

    @abstractmethod
    def get_frame(self) -> Optional[np.ndarray]:
        ...

    @abstractmethod
    def stop(self) -> None:
        ...
    
