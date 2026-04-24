"""5ビット固定重み符号（重み=2）による10ID エンコーディング。

有効パターンはちょうど10種で最小ハミング距離=2。
単一ビット誤りは必ず無効パターンになるため検出可能。
"""

# ID 0〜9 に対応する5ビットパターン（重み=2、昇順）
_PATTERNS: tuple[tuple[int, ...], ...] = (
    (0, 0, 0, 1, 1),  # ID 0: 00011
    (0, 0, 1, 0, 1),  # ID 1: 00101
    (0, 0, 1, 1, 0),  # ID 2: 00110
    (0, 1, 0, 0, 1),  # ID 3: 01001
    (0, 1, 0, 1, 0),  # ID 4: 01010
    (0, 1, 1, 0, 0),  # ID 5: 01100
    (1, 0, 0, 0, 1),  # ID 6: 10001
    (1, 0, 0, 1, 0),  # ID 7: 10010
    (1, 0, 1, 0, 0),  # ID 8: 10100
    (1, 1, 0, 0, 0),  # ID 9: 11000
)

_PATTERN_TO_ID: dict[tuple[int, ...], int] = {p: i for i, p in enumerate(_PATTERNS)}


def encode(id_: int) -> tuple[int, ...]:
    """ID (0-9) → 5ビットパターン。"""
    if not 0 <= id_ <= 9:
        raise ValueError(f"ID must be 0-9, got {id_}")
    return _PATTERNS[id_]


def decode(bits: tuple[int, ...]) -> int | None:
    """5ビットパターン → ID。無効パターン（重みが2以外・未定義）は None。"""
    return _PATTERN_TO_ID.get(bits)
