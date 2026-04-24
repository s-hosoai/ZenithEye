"""インタラクティブなカメラ-屋内座標キャリブレーション（白色LED使用）。"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

from led_detector import LEDDetector, LEDPoint
from coordinate_mapper import CoordinateMapper

CAMERA_INDEX = 0
TARGET_WIDTH = 1920
TARGET_HEIGHT = 1080
TARGET_FPS = 30
DISPLAY_SCALE = 0.5  # 表示時に縮小（1920x1080 → 960x540）

_DATA_DIR = Path(__file__).parent.parent / "data"
DEFAULT_POINTS_FILE = _DATA_DIR / "calibration_points.json"
DEFAULT_OUTPUT = _DATA_DIR / "homography.npz"


def load_points(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["points"]


def open_camera(index: int) -> cv2.VideoCapture:
    cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, TARGET_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, TARGET_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, TARGET_FPS)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    return cap


def draw_overlay(
    frame: np.ndarray,
    current: dict,
    idx: int,
    total: int,
    led: LEDPoint | None,
    done_pixels: list[tuple[float, float]],
) -> np.ndarray:
    disp = frame.copy()
    h, w = disp.shape[:2]

    # 上部帯に現在のポイント指示を表示
    cv2.rectangle(disp, (0, 0), (w, 85), (0, 0, 0), -1)
    cv2.putText(
        disp,
        f"[{idx}/{total}] {current['label']}  ->  ({current['x_mm']}, {current['y_mm']}) mm",
        (20, 38), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2,
    )
    cv2.putText(
        disp,
        "SPACE: capture  |  R: redo  |  Q: quit",
        (20, 72), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (160, 160, 160), 1,
    )

    # 検出中の LED
    if led:
        cx, cy = int(led.x), int(led.y)
        cv2.circle(disp, (cx, cy), 18, (0, 255, 255), 2)
        cv2.drawMarker(disp, (cx, cy), (0, 255, 255), cv2.MARKER_CROSS, 24, 2)
        cv2.putText(
            disp, f"({cx}, {cy})", (cx + 20, cy - 8),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1,
        )
    else:
        cv2.putText(
            disp, "LED not detected", (20, h - 20),
            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2,
        )

    # 確定済みポイントを番号付きで描画
    for i, (px, py) in enumerate(done_pixels):
        cv2.circle(disp, (int(px), int(py)), 8, (0, 255, 0), -1)
        cv2.putText(
            disp, str(i + 1), (int(px) + 10, int(py) - 6),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1,
        )

    return cv2.resize(disp, (int(w * DISPLAY_SCALE), int(h * DISPLAY_SCALE)))


def compute_homography(
    pixel_pts: list[tuple[float, float]],
    world_pts: list[tuple[float, float]],
) -> tuple[np.ndarray, float]:
    src = np.array(pixel_pts, dtype=np.float32)
    dst = np.array(world_pts, dtype=np.float32)
    H, _ = cv2.findHomography(src, dst, cv2.RANSAC)
    projected = cv2.perspectiveTransform(src.reshape(-1, 1, 2), H).reshape(-1, 2)
    rmse = float(np.sqrt(np.mean(np.sum((projected - dst) ** 2, axis=1))))
    return H, rmse


def run(
    points_file: Path = DEFAULT_POINTS_FILE,
    output: Path = DEFAULT_OUTPUT,
    camera_index: int = CAMERA_INDEX,
) -> None:
    cal_points = load_points(points_file)
    if len(cal_points) < 4:
        print("Error: need at least 4 calibration points.")
        return

    cap = open_camera(camera_index)
    if not cap.isOpened():
        print(f"Error: camera {camera_index} could not be opened.")
        return

    detector = LEDDetector(colors=["white"])
    pixel_pts: list[tuple[float, float]] = []
    world_pts: list[tuple[float, float]] = []
    i = 0

    print(f"Calibration: {len(cal_points)} points  |  output: {output}")

    while i < len(cal_points):
        ret, frame = cap.read()
        if not ret:
            break

        leds = detector.detect(frame)
        led = max(leds, key=lambda l: l.area) if leds else None

        disp = draw_overlay(frame, cal_points[i], i + 1, len(cal_points), led, pixel_pts)
        cv2.imshow("ZenithEye Calibration", disp)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            print("Cancelled.")
            cap.release()
            cv2.destroyAllWindows()
            return
        elif key == ord(" ") and led is not None:
            pixel_pts.append((led.x, led.y))
            world_pts.append((cal_points[i]["x_mm"], cal_points[i]["y_mm"]))
            print(f"  [{i+1}/{len(cal_points)}] {cal_points[i]['label']}: pixel ({led.x:.1f}, {led.y:.1f})")
            i += 1
        elif key == ord("r") and pixel_pts:
            pixel_pts.pop()
            world_pts.pop()
            i -= 1
            print(f"  Redo: back to point {i+1}")

    cap.release()
    cv2.destroyAllWindows()

    if len(pixel_pts) < 4:
        print("Not enough points captured.")
        return

    H, rmse = compute_homography(pixel_pts, world_pts)
    mapper = CoordinateMapper(H)
    mapper.save(output)
    print(f"Saved: {output}")
    print(f"Reprojection RMSE: {rmse:.1f} mm")


if __name__ == "__main__":
    points_file = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_POINTS_FILE
    run(points_file)
