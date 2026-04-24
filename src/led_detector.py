"""HSVマスキングによるLED光点の検出とピクセル座標抽出。"""
from dataclasses import dataclass

import cv2
import numpy as np

# 蛍光灯環境で誤検出が少ないよう、彩度・明度を高めに設定
_COLOR_RANGES: dict[str, list[tuple[np.ndarray, np.ndarray]]] = {
    "red": [
        (np.array([0, 160, 160]), np.array([10, 255, 255])),
        # 赤は色相が0°と180°で折り返すため2範囲必要
        (np.array([170, 160, 160]), np.array([180, 255, 255])),
    ],
    "green": [
        (np.array([40, 160, 160]), np.array([80, 255, 255])),
    ],
    "blue": [
        (np.array([100, 160, 160]), np.array([130, 255, 255])),
    ],
    # キャリブレーション用。彩度が低く明度が高い領域を抽出
    "white": [
        (np.array([0, 0, 250]), np.array([180, 40, 255])),
    ],
}

# 前方（ID用）に割り当てる色
ID_COLOR = "red"

_DILATE_KERNEL = np.ones((3, 3), np.uint8)
_DILATE_ITER = 2

MIN_AREA = 5
MAX_AREA = 500

_DEFAULT_COLORS = ["red", "green", "blue"]


@dataclass
class LEDPoint:
    color: str
    x: float  # ピクセル座標 (centroid)
    y: float
    area: float


class LEDDetector:
    def __init__(
        self,
        min_area: int = MIN_AREA,
        max_area: int = MAX_AREA,
        colors: list[str] | None = None,
    ):
        self.min_area = min_area
        self.max_area = max_area
        self.colors = colors if colors is not None else _DEFAULT_COLORS

    def detect(self, frame: np.ndarray) -> list[LEDPoint]:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        results: list[LEDPoint] = []

        for color in self.colors:
            ranges = _COLOR_RANGES[color]
            mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
            for lo, hi in ranges:
                mask |= cv2.inRange(hsv, lo, hi)

            mask = cv2.dilate(mask, _DILATE_KERNEL, iterations=_DILATE_ITER)
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            for cnt in contours:
                area = cv2.contourArea(cnt)
                if not (self.min_area <= area <= self.max_area):
                    continue
                m = cv2.moments(cnt)
                if m["m00"] == 0:
                    continue
                cx = m["m10"] / m["m00"]
                cy = m["m01"] / m["m00"]
                results.append(LEDPoint(color=color, x=cx, y=cy, area=area))

        return results
