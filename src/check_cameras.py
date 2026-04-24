"""利用可能なカメラインデックスをスキャンして表示する。"""
import cv2


def scan_cameras(max_index: int = 5) -> list[int]:
    available = []
    for i in range(max_index):
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
        if cap.isOpened():
            w = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
            h = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
            fps = cap.get(cv2.CAP_PROP_FPS)
            print(f"  [{i}] {int(w)}x{int(h)} @ {fps:.0f}fps")
            available.append(i)
            cap.release()
        else:
            print(f"  [{i}] not found")
    return available


if __name__ == "__main__":
    print("Scanning cameras...")
    found = scan_cameras()
    print(f"\nAvailable indices: {found}")
