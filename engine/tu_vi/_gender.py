"""Chuẩn hóa giới tính Tử Vi (Unicode NFC + trim + lower) dùng chung nội bộ `engine/tu_vi/`.

Tách riêng để các bộ phân tích không nhập ngược lên `engine/cross_paradigm/`.
"""
from __future__ import annotations

import unicodedata


def norm_gender(gender: object, *, default: str = "nam") -> str:
    """Trả 'nam', 'nữ', hoặc `default` khi rỗng/không nhận diện."""
    g = unicodedata.normalize("NFC", str(gender or "")).strip().lower()
    if not g:
        return default
    parts = g.split()
    if g in ("nữ", "nu", "female", "f") or (len(parts) >= 2 and parts[0] in ("nữ", "nu")):
        return "nữ"
    if g in ("nam", "male", "m") or (len(parts) >= 2 and parts[0] == "nam"):
        return "nam"
    return default
