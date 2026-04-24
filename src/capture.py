"""C922n からの最高解像度キャプチャとリアルタイム表示。"""
import cv2

# C922n: 1920x1080@30fps が上限
CAMERA_INDEX = 0
TARGET_WIDTH = 1920
TARGET_HEIGHT = 1080
TARGET_FPS = 30


def open_camera(index: int) -> cv2.VideoCapture:
    cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, TARGET_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, TARGET_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, TARGET_FPS)
    # バッファを最小化してレイテンシを抑える
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    return cap


def print_camera_info(cap: cv2.VideoCapture) -> None:
    w = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
    h = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
    fps = cap.get(cv2.CAP_PROP_FPS)
    print(f"Camera opened: {int(w)}x{int(h)} @ {fps:.0f}fps")


def run(camera_index: int = CAMERA_INDEX) -> None:
    cap = open_camera(camera_index)
    if not cap.isOpened():
        print(f"Error: camera index {camera_index} could not be opened.")
        return

    print_camera_info(cap)
    print("Press 'q' to quit, 's' to save a frame.")

    frame_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to read frame.")
            break

        frame_count += 1
        cv2.putText(
            frame,
            f"ZenithEye | frame {frame_count}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (0, 255, 0),
            2,
        )
        cv2.imshow("ZenithEye", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord("s"):
            path = f"../data/capture_{frame_count:05d}.png"
            cv2.imwrite(path, frame)
            print(f"Saved: {path}")

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    run(CAMERA_INDEX)
