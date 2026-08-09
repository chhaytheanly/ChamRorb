import time

class FPSCounter:
    
    def __init__(self, alpha: float = 0.1):
        self.alpha = alpha
        self.prev_time = time.perf_counter()
        self.fps = 0.0

    def update(self) -> float:
        curr_time = time.perf_counter()
        dt = curr_time - self.prev_time
        
        if dt > 0:
            current_fps = 1.0 / dt
            fps = current_fps if fps == 0.0 else (fps * 0.9 + current_fps * 0.1)
        
        self.prev_time = curr_time
        return self.fps

    def get_fps(self) -> float:
        return self.fps