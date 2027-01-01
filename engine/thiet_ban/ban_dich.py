"""Bản dịch bổ sung (read-only, trong engine/) cho các điều văn Thiết Bản thiếu/lỗi bản dịch.

Đặt dưới `engine/thiet_ban/` (không nằm trong `data/`) để không bị bind-mount volume che khi deploy VPS.
Chỉ bổ sung khi DB trả `None`/rỗng hoặc chứa bản dịch sót chữ Hán / Hán-Việt thô đã rà soát rõ mã số.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

_JSON_PATH = Path(__file__).with_name("ban_dich_bo_sung.json")


@lru_cache(maxsize=1)
def _load_overrides() -> dict[int, str]:
    raw = json.loads(_JSON_PATH.read_text(encoding="utf-8"))
    return {int(k): str(v).strip() for k, v in raw.items() if str(v).strip()}


def ap_dung_ban_dich(seq_no: Any, vi: str | None) -> str | None:
    """Ưu tiên bản dịch sạch đã duyệt nếu `seq_no` nằm trong bảng bổ sung."""
    try:
        key = int(seq_no)
    except (TypeError, ValueError):
        return vi
    if isinstance(seq_no, bool):
        return vi
    override = _load_overrides().get(key)
    if override:
        return override
    return vi
