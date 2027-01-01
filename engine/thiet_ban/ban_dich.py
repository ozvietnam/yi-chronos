"""Bản dịch bổ sung (read-only, trong engine/) cho các điều văn Thiết Bản đã rà soát rõ từng bản in.

Đặt dưới `engine/thiet_ban/` (không nằm trong `data/`) để không bị bind-mount volume che khi deploy VPS.
Chỉ áp dụng khi khớp **đồng thời** `(corpus, seq_no)` VÀ nguyên văn `zh` sau chuẩn hóa dấu câu/khoảng trắng
(giữ nghiêm Iron Rule #3: tuyệt đối không ghi đè chéo giữa `thiet-ban-than-so` và `thiet-ban-than-so-tujie`).
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

_JSON_PATH = Path(__file__).with_name("ban_dich_bo_sung.json")
_RE_PUNCT_WS = re.compile(r"[\s，。、；！？：,.!?;:「」『』（）()]+")
_RE_OCR_LEAD = re.compile(r"^(?:[A-Za-z0-9]{1,2}|[电少]) {2,}")


def chuan_hoa_zh(raw: str | None) -> str:
    """Chuẩn hóa nguyên văn chữ Hán bằng cách bỏ khoảng trắng và dấu câu để đối chiếu chính xác."""
    if not isinstance(raw, str):
        return ""
    return _RE_PUNCT_WS.sub("", raw)


def clean_display_zh(raw: str | None) -> str:
    """Gọt rác OCR thừa ở đầu/cuối câu Hán khi hiển thị (chạy SAU khi đối chiếu `ap_dung_ban_dich`)."""
    if not isinstance(raw, str) or "  " not in raw:
        return raw if isinstance(raw, str) else ""
    out = _RE_OCR_LEAD.sub("", raw)
    # Tách hậu tố OCR O(n) (không dùng regex tránh ReDoS trên chuỗi khoảng trắng dài)
    if "     " in out:
        stripped = out.rstrip(" ")
        head, sep, tail = stripped.rpartition("     ")
        if sep and 1 <= len(tail) <= 2 and " " not in tail:
            out = head
    return out.strip()


@lru_cache(maxsize=1)
def _load_overrides() -> dict[tuple[str, int], tuple[str, str]]:
    raw = json.loads(_JSON_PATH.read_text(encoding="utf-8"))
    out: dict[tuple[str, int], tuple[str, str]] = {}
    for key, entry in raw.items():
        corpus, sep, seq_s = str(key).partition(":")
        if not sep or not corpus:
            continue
        zh_norm = chuan_hoa_zh(entry.get("zh_norm"))
        vi = str(entry.get("vi") or "").strip()
        if zh_norm and vi:
            out[(corpus, int(seq_s))] = (zh_norm, vi)
    return out


def ap_dung_ban_dich(
    seq_no: Any,
    vi: str | None,
    *,
    corpus: str | None = None,
    zh: str | None = None,
) -> str | None:
    """Trả bản dịch sạch đã duyệt khi khớp cả `(corpus, seq_no)` và `zh` chuẩn hóa; ngược lại giữ `vi`."""
    if isinstance(seq_no, (bool, float)) or not corpus:
        return vi
    try:
        key_seq = int(seq_no)
    except (TypeError, ValueError):
        return vi
    entry = _load_overrides().get((corpus, key_seq))
    if not entry:
        return vi
    expected_zh, override_vi = entry
    if chuan_hoa_zh(zh) != expected_zh:
        return vi
    return override_vi
