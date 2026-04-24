"""カメラピクセル座標→屋内座標（mm）の変換。"""
from pathlib import Path

import cv2
import numpy as np


class CoordinateMapper:
    def __init__(self, homography: np.ndarray):
        self.H = homography

    @classmethod
    def load(cls, path: str | Path) -> "CoordinateMapper":
        data = np.load(path)
        return cls(data["homography"])

    def pixel_to_world(self, x: float, y: float) -> tuple[float, float]:
        pt = np.array([[[x, y]]], dtype=np.float32)
        result = cv2.perspectiveTransform(pt, self.H)
        return float(result[0][0][0]), float(result[0][0][1])

    def save(self, path: str | Path) -> None:
        np.savez(path, homography=self.H)
