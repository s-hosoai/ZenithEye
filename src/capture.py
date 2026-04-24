"""C922n からの最高解像度キャプチャ・LED検出オーバーレイ表示。"""
import cv2

from led_detector import LEDDetector, LEDPoint

CAMERA_INDEX = 0
TARGET_WIDTH = 1920
TARGET_HEIGHT = 1080
TARGET_FPS = 30

# OpenCV描画色 (BGR)
_DRAW_COLOR: dict[str, tuple[int, int, int]] = {
    "red": (0, 0, 255),
    "green": (0, 255, 0),
    "blue": (255, 0, 0),
}


def open_camera(index: int) -> cv2.VideoCapture:
    cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, TARGET_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, TARGET_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, TARGET_FPS)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    return cap


def draw_leds(frame, leds: list[LEDPoint]) -> None:
    for led in leds:
        bgr = _DRAW_COLOR.get(led.color, (255, 255, 255))
        cx, cy = int(led.x), int(led.y)
        cv2.circle(frame, (cx, cy), 10, bgr, 2)
        cv2.drawMarker(frame, (cx, cy), bgr, cv2.MARKER_CROSS, 10, 1)
        label = f"{led.color} ({cx},{cy})"
        cv2.putText(frame, label, (cx + 12, cy - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.5, bgr, 1)


def draw_stats(frame, leds: list[LEDPoint]) -> None:
    counts = {}
    for led in leds:
        counts[led.color] = counts.get(led.color, 0) + 1
    text = "  ".join(f"{c}:{n}" for c, n in counts.items()) if counts else "no LED"
    cv2.putText(frame, f"LEDs: {text}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 2)


def run(camera_index: int = CAMERA_INDEX) -> None:
    cap = open_camera(camera_index)
    if not cap.isOpened():
        print(f"Error: camera index {camera_index} could not be opened.")
        return

    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    print(f"Camera opened: {w}x{h} @ {fps:.0f}fps")
    print("Press 'q' to quit, 's' to save frame, 'd' to toggle LED detection.")

    detector = LEDDetector()
    detection_on = True
    frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to read frame.")
            break

        frame_count += 1

        if detection_on:
            leds = detector.detect(frame)
            draw_leds(frame, leds)
            draw_stats(frame, leds)
        else:
            cv2.putText(frame, "detection: OFF", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (100, 100, 100), 2)

        cv2.imshow("ZenithEye", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord("d"):
            detection_on = not detection_on
        elif key == ord("s"):
            path = f"../data/capture_{frame_count:05d}.png"
            cv2.imwrite(path, frame)
            print(f"Saved: {path}")

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    run(CAMERA_INDEX)
