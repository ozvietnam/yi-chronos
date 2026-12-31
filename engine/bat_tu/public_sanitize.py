# -*- coding: utf-8 -*-
"""Làm sạch trích dẫn sách bản quyền hiện đại & số trang tại ranh giới công khai Bát Tự / Hà Lạc.

Chỉ áp dụng ở tầng API HTTP và PDF xuất công khai (giữ nguyên dữ liệu nội bộ trong engine để
không phá vỡ các bài kiểm thử đơn vị đối chiếu sách gốc). Mọi biểu thức chính quy đều tuyến tính O(n).
"""
from __future__ import annotations

import re
from typing import Any

_DROP_PUBLIC_KEYS: frozenset[str] = frozenset({
    "trang",
    "trang_phep_co",
    "trang_thoi",
    "trang_danh_gia",
    "van_trang",
    "page",
    "pages",
})

_RENAME_PUBLIC_KEYS: dict[str, str] = {
    "hoang_tuan_cross": "tham_khao_tuong_so",
}

_PLAIN_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("Thiệu Vĩ Hoa & Trần Viên — Dự đoán theo Tứ trụ (NXB Văn hóa Thông tin, dịch giả Nguyễn Văn Mậu, tái bản lần 4)", "Hệ quy chiếu Tứ Trụ cổ truyền"),
    ("Thiệu Vĩ Hoa & Trần Viên", "hệ quy chiếu Tứ Trụ"),
    ("NXB Văn hóa Thông tin, dịch giả Nguyễn Văn Mậu, tái bản lần 4", "tư liệu cổ truyền"),
    ("NXB Văn hóa Thông tin", "tư liệu cổ truyền"),
    ("dịch giả Nguyễn Văn Mậu", "bản dịch cổ truyền"),
    ("Nguyễn Văn Mậu", "bản dịch cổ truyền"),
    ("tái bản lần 4", ""),
    ("Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»", "hệ quy chiếu Tứ Trụ"),
    ("Thiệu Vĩ Hoa, «Chu Dịch dự đoán học»", "hệ quy chiếu Chu Dịch"),
    ("Thiệu Vĩ Hoa", "hệ quy chiếu Tứ Trụ"),
    ("Trần Viên", "hệ quy chiếu Tứ Trụ"),
    ("«Dự đoán theo Tứ trụ»", "hệ quy chiếu Tứ Trụ"),
    ("Dự đoán theo Tứ trụ", "hệ quy chiếu Tứ Trụ"),
    ("«Chu Dịch dự đoán học»", "hệ quy chiếu Chu Dịch"),
    ("Chu Dịch dự đoán học", "hệ quy chiếu Chu Dịch"),
    ("Xuân Cang, «Tám chữ Hà Lạc và quỹ đạo đời người»", "hệ quy chiếu Hà Lạc cổ truyền"),
    ("Xuân Cang, «Tám chữ Hà Lạc»", "hệ quy chiếu Hà Lạc cổ truyền"),
    ("Xuân Cang «Bát Tự Hà Lạc và Quỹ Đạo Đời Người»", "hệ quy chiếu Hà Lạc cổ truyền"),
    ("Xuân Cang — Tám chữ Hà Lạc và quỹ đạo đời người", "hệ quy chiếu Hà Lạc cổ truyền"),
    ("«Tám chữ Hà Lạc và quỹ đạo đời người»", "hệ quy chiếu Hà Lạc cổ truyền"),
    ("Tám chữ Hà Lạc và quỹ đạo đời người", "hệ quy chiếu Hà Lạc cổ truyền"),
    ("Bát Tự Hà Lạc và Quỹ Đạo Đời Người", "hệ quy chiếu Hà Lạc cổ truyền"),
    ("Bát Tự Hà Lạc & Quỹ Đạo Đời Người", "hệ quy chiếu Hà Lạc cổ truyền"),
    ("«Tám chữ Hà Lạc»", "hệ quy chiếu Hà Lạc cổ truyền"),
    ("Tám chữ Hà Lạc", "hệ quy chiếu Hà Lạc cổ truyền"),
    ("Xuân Cang", "hệ quy chiếu Hà Lạc cổ truyền"),
    ("Hoàng Tuấn — Lý Thuyết Tượng Số", "hệ quy chiếu Tượng Số"),
    ("Hoàng Tuấn — Lý thuyết Tượng số", "hệ quy chiếu Tượng Số"),
    ("Lý Thuyết Tượng Số", "hệ quy chiếu Tượng Số"),
    ("Lý thuyết Tượng số", "hệ quy chiếu Tượng Số"),
    ("Hoàng Tuấn", "hệ quy chiếu Tượng Số"),
    (", kèm số trang", ""),
    ("kèm số trang", "theo hệ quy chiếu cổ truyền"),
)

# Regex tuyến tính O(n) (không lặp lồng, giới hạn khoảng trắng cố định để chống ReDoS).
_TR_RANGE_RE = re.compile(r"\b[Tt]r\.\s*\d{1,4}(?:\s*[-–]\s*\d{1,4})?(?:\s*,\s*\d{1,4}(?:\s*[-–]\s*\d{1,4})?)*")
_P_PAGE_RE = re.compile(r"(?:^|(?<=[\s(,;]))p\.?\s*[1-9]\d{0,3}(?:[-–][1-9]\d{0,3})?(?=[)\s.,;:]|$)")
_TRANG_PAGE_RE = re.compile(r"\btrang\s+\d{1,4}(?:[-–]\d{1,4})?", re.IGNORECASE)
_EMPTY_PAREN_RE = re.compile(r"\([,;\s–-]{0,6}\)")
_MULTI_SPACE_RE = re.compile(r"[ \t]{2,}")
_PUNCT_SPACE_RE = re.compile(r"(?<=\S)[ \t]+([.,;:])")


def clean_bat_tu_public_text(text: str) -> str:
    """Làm sạch tên tác giả/sách hiện đại, NXB, dịch giả và số trang khỏi chuỗi công khai (O(n))."""
    if not text:
        return text
    s = text
    for old, new in _PLAIN_REPLACEMENTS:
        if old in s:
            s = s.replace(old, new)
    low = s.lower()
    if "tr." in low:
        s = _TR_RANGE_RE.sub("", s)
    if "p" in low:
        s = _P_PAGE_RE.sub("", s)
    if "trang " in low:
        s = _TRANG_PAGE_RE.sub("", s)
    # Dọn ngoặc rỗng & khoảng trắng dư theo thời gian tuyến tính
    if "(" in s:
        s = _EMPTY_PAREN_RE.sub("", s)
        s = s.replace("( ", "(").replace(" )", ")").replace(",)", ")").replace("(,", "(")
        s = _EMPTY_PAREN_RE.sub("", s)
    s = _PUNCT_SPACE_RE.sub(r"\1", s)
    s = _MULTI_SPACE_RE.sub(" ", s).strip()
    # Dọn dấu phẩy/chấm lửng thừa sau khi gỡ "tr. XX"
    s = s.replace("hệ quy chiếu Tứ Trụ, hệ quy chiếu Tứ Trụ", "hệ quy chiếu Tứ Trụ")
    s = s.replace("hệ quy chiếu Tứ Trụ · hệ quy chiếu Tứ Trụ", "hệ quy chiếu Tứ Trụ")
    s = s.replace("hệ quy chiếu Tứ Trụ, .", "hệ quy chiếu Tứ Trụ.")
    s = s.replace("hệ quy chiếu Hà Lạc cổ truyền, .", "hệ quy chiếu Hà Lạc cổ truyền.")
    s = s.replace(", .", ".").replace(".,", ",").strip(" ,")
    return s


def sanitize_bat_tu_public(obj: Any) -> Any:
    """Đệ quy làm sạch dict/list/str trả ra API công khai Bát Tự và Hà Lạc."""
    if isinstance(obj, str):
        return clean_bat_tu_public_text(obj)
    if isinstance(obj, list):
        return [sanitize_bat_tu_public(v) for v in obj]
    if isinstance(obj, dict):
        out: dict[Any, Any] = {}
        for k, v in obj.items():
            if k in _DROP_PUBLIC_KEYS:
                continue
            new_key = _RENAME_PUBLIC_KEYS.get(k, k)
            out[new_key] = sanitize_bat_tu_public(v)
        return out
    return obj
