"""発光パターン時系列からのID検出とフレーム間LED追跡。"""
from dataclasses import dataclass, field
import math

from pattern_encoder import decode

# プロトコル定数（30fps基準、変更時はここだけ修正）
FRAMES_PER_BIT = 3
START_MARKER_FRAMES = 9   # 3ビット分のON
GAP_FRAMES = 3            # 1ビット分のOFF
DATA_BITS = 5
DATA_FRAMES = DATA_BITS * FRAMES_PER_BIT  # 15


class IDDetector:
    """1つの赤色LED光点に対する点滅パターンID検出器。

    update(is_on) を毎フレーム呼ぶことでIDを検出する。
    """

    def __init__(self) -> None:
        self._state = "searching"
        self._counter = 0
        self._bit_frames: list[int] = []

    def update(self, is_on: bool) -> int | None:
        """1フレームのON/OFF状態を入力し、IDが確定したら返す。"""
        v = 1 if is_on else 0

        if self._state == "searching":
            if v == 1:
                self._counter += 1
                if self._counter >= START_MARKER_FRAMES:
                    self._state = "gap"
                    self._counter = 0
            else:
                self._counter = 0

        elif self._state == "gap":
            if v == 0:
                self._counter += 1
                if self._counter >= GAP_FRAMES:
                    self._state = "reading"
                    self._counter = 0
                    self._bit_frames = []
            else:
                # スタートマーカー延長中、ギャップカウンタをリセット
                self._counter = 0

        elif self._state == "reading":
            self._bit_frames.append(v)
            if len(self._bit_frames) == DATA_FRAMES:
                result = self._decode()
                self._reset()
                return result

        return None

    def _decode(self) -> int | None:
        # 各ビット期間で多数決（3フレーム中2以上ONならbit=1）
        bits = tuple(
            1 if sum(self._bit_frames[i * FRAMES_PER_BIT:(i + 1) * FRAMES_PER_BIT]) >= 2 else 0
            for i in range(DATA_BITS)
        )
        return decode(bits)

    def _reset(self) -> None:
        self._state = "searching"
        self._counter = 0
        self._bit_frames = []


@dataclass
class _Track:
    x: float
    y: float
    detector: IDDetector = field(default_factory=IDDetector)
    missing: int = 0
    last_id: int | None = None


@dataclass
class TrackResult:
    x: float
    y: float
    last_id: int | None


class LEDTracker:
    """フレーム間で赤色LED光点を追跡し、IDDetector を管理する。

    各フレームで検出された赤色LED点群を update() に渡すと、
    各トラックの最新ID検出結果を返す。
    """

    def __init__(self, max_distance: float = 50.0, max_missing: int = 10) -> None:
        self.max_distance = max_distance
        self.max_missing = max_missing
        self._tracks: dict[int, _Track] = {}
        self._next_id = 0

    def update(self, points: list) -> list[TrackResult]:
        """
        points: LEDPoint のリスト（color=="red" のもの）
        Returns: TrackResult のリスト（位置と最新ID）
        """
        matched_tracks: set[int] = set()
        matched_points: set[int] = set()

        # 既存トラックと新規点群のマッチング（最近傍）
        for tid, track in self._tracks.items():
            best_dist = self.max_distance
            best_pi = -1
            for pi, pt in enumerate(points):
                if pi in matched_points:
                    continue
                dist = math.hypot(pt.x - track.x, pt.y - track.y)
                if dist < best_dist:
                    best_dist = dist
                    best_pi = pi
            if best_pi >= 0:
                pt = points[best_pi]
                track.x, track.y = pt.x, pt.y
                track.missing = 0
                matched_tracks.add(tid)
                matched_points.add(best_pi)
                detected_id = track.detector.update(True)
                if detected_id is not None:
                    track.last_id = detected_id

        # マッチしなかったトラックはOFF扱い
        for tid, track in self._tracks.items():
            if tid not in matched_tracks:
                track.missing += 1
                track.detector.update(False)

        # 新規点群に新トラックを生成
        for pi, pt in enumerate(points):
            if pi not in matched_points:
                self._tracks[self._next_id] = _Track(x=pt.x, y=pt.y)
                self._next_id += 1

        # 長期間消失したトラックを削除
        self._tracks = {
            tid: t for tid, t in self._tracks.items()
            if t.missing <= self.max_missing
        }

        return [
            TrackResult(x=t.x, y=t.y, last_id=t.last_id)
            for t in self._tracks.values()
        ]
