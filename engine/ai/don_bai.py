"""Dọn bài trước khi tới tay khách: bỏ các mục nội bộ mà khuôn persona cũ bắt máy viết kèm (ADR-0028).

Persona của các sage vốn viết cho bảng việc Hermes, nên đòi thêm "## GAP" (thiếu dữ liệu gì), "## IMPROVE" (sửa máy ra sao). Đo
trên máy chủ thật 23/12/2026: cả 14 bài luận cung khách đã mua đều kèm mục ấy, có dòng "target: engine.tu_vi.per_cung".
"""
from __future__ import annotations

import re

_TIEU_DE = re.compile(r"^\s*(#{1,6})\s*(.*?)\s*#*\s*$")
_BO_CA_MUC = re.compile(r"^\W*(?:GAPS?|CRITIQUE|improve[_ ]system)\b", re.IGNORECASE)
_BO_TIEU_DE = re.compile(r"^\W*(?:READ|REACT|REVISE|ĐỌC|IMPROVE|VÒNG\s+\S+|PHASE\s+\d.*)\W*$", re.IGNORECASE)
_CHO_NGUOI_XEM = re.compile(r"^\W*(?:improve[_ ]user|ADVICE)\W*$", re.IGNORECASE)
_DONG_NOI_BO = re.compile(r"^\W*(?:chart|engine|context|data)_gap\b|^\W*(?:target|priority|rationale)\s*:\s|\bengine\.[a-z_]+\.", re.IGNORECASE)


def _bo_chu_vo(dong: str) -> str:
    """Máy viết đôi khi nhả chữ vỡ mã ("bên ngo\ufffd"): bỏ câu có chữ ấy, giữ các câu còn lại của đoạn."""
    if "\ufffd" not in dong:
        return dong
    return " ".join(c for c in re.split(r"(?<=[.!?…])\s+", dong) if "\ufffd" not in c)


def bo_muc_noi_bo(van: str) -> str:
    """Bỏ trọn mục GAP / CRITIQUE / improve_system và câu có chữ vỡ mã; gỡ tiêu đề kỹ thuật; lời khuyên cho người xem thì giữ, đổi tên mục."""
    ra: list[str] = []
    dang_bo = 0                                   # cấp tiêu đề của mục đang bỏ, 0 = đang giữ
    for d in (van or "").split("\n"):
        m = _TIEU_DE.match(d)
        if m:
            cap, ten = len(m.group(1)), m.group(2)
            if _BO_CA_MUC.match(ten):
                dang_bo = cap
                continue
            if dang_bo and cap > dang_bo and not _CHO_NGUOI_XEM.match(ten):
                continue
            dang_bo = 0
            if _CHO_NGUOI_XEM.match(ten):
                ra.append(f"{m.group(1)} Gợi ý cho mình")
                continue
            if _BO_TIEU_DE.match(ten):
                continue
        if dang_bo or _DONG_NOI_BO.search(d):
            continue
        ra.append(_bo_chu_vo(d))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(ra)).strip()
