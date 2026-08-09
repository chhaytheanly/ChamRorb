from dataclasses import dataclass

import numpy as np


@dataclass
class AABB:
    xmin: float
    ymin: float
    xmax: float
    ymax: float


class OBB:

    def __init__(self, row: float, col: float, w: float, h: float, phi: float):
        self.row = row
        self.col = col
        self.w = w
        self.h = h
        self.phi = phi

    def to_aabb(self) -> AABB:
        cos_a = abs(np.cos(self.phi))
        sin_a = abs(np.sin(self.phi))
        half_w = self.w / 2
        half_h = self.h / 2

        rotated_w = half_w * cos_a + half_h * sin_a
        rotated_h = half_w * sin_a + half_h * cos_a

        return AABB(
            xmin=self.col - rotated_w,
            ymin=self.row - rotated_h,
            xmax=self.col + rotated_w,
            ymax=self.row + rotated_h,
        )
