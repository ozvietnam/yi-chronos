# -*- coding: utf-8 -*-
"""Bộ làm sạch đầu ra công khai cho các tuyến HTTP Kỳ Môn Độn Giáp.

Giữ nguyên dữ liệu đối chiếu nội bộ trong `engine/ky_mon/*.py` (phục vụ kiểm thử đơn vị sẵn có),
nhưng loại bỏ tên tác giả hiện đại (`Đàm Liên`), số trang sách in (`tr. XX`, `trang XX`),
số chương sách in và nhãn nội bộ (`Iron Rule`) trước khi trả JSON cho người dùng.
"""
from __future__ import annotations

import re
from typing import Any

_PARENTHETICAL_CITE_RE = re.compile(
    r"\s*\([^()]*Đàm Liên[^()]*\)",
    re.IGNORECASE,
)
_INLINE_PAGE_CITE_RE = re.compile(
    r",?\s*Đàm Liên(?:\s+(?:Chương|chương)\s+[IVX0-9, ]+)?\s*(?:tr\.?|trang)\s*\d+(?:\s*[–-]\s*\d+)?",
    re.IGNORECASE,
)
_BARE_PAGE_CITE_RE = re.compile(
    r"\s*\((?:tr\.?|trang)\s*\d+(?:\s*[–-]\s*\d+)?\)",
    re.IGNORECASE,
)
_TEXT_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("theo hệ Đàm Liên", "theo hệ cổ truyền"),
    ("theo sách Đàm Liên", "theo cổ thư Kỳ Môn"),
    ("Theo sách Đàm Liên:", "Theo cổ thư Kỳ Môn:"),
    ("theo Đàm Liên (sách tham chiếu)", "theo khảo cứu cổ điển"),
    ("theo Đàm Liên", "theo cổ thư Kỳ Môn"),
    ("sách Đàm Liên trình bày", "sách cổ trình bày"),
    ("sách Đàm Liên", "cổ thư Kỳ Môn"),
    ("Đàm Liên trình bày chi tiết chương 4, 5, 6", "Trình bày chi tiết trong cổ thư Kỳ Môn"),
    ("Đàm Liên thẳng thắn:", "Cổ thư lưu ý:"),
    ("Đàm Liên bác bỏ", "Cách đọc khoa học bác bỏ"),
    ("Đàm Liên dùng nhiều", "Cổ thư dùng nhiều"),
    ("Đàm Liên gắn", "Cổ thư gắn"),
    ("Đàm Liên chép:", "Cổ thư chép:"),
    ("Đàm Liên dặn:", "Cổ thư dặn:"),
    ("Đàm Liên dạy", "Cổ thư ghi"),
    ("Đàm Liên:", "Cổ thư Kỳ Môn:"),
    ("Đàm Liên Chương II", "phép vận dụng cổ truyền"),
    ("Đàm Liên Chương I", "quy thức cổ truyền"),
    ("Đàm Liên", "cổ thư Kỳ Môn"),
    ("Iron Rule #4", "nguyên tắc đọc đồng dạng"),
    ("Iron Rule", "nguyên tắc đọc đồng dạng"),
)
_KEY_RENAMES = {
    "paradigm": "goc_nhin",
    "paradigm_alignment": "goc_nhin_dong_dieu",
}


def sanitize_ky_mon_text(text: str) -> str:
    """Làm sạch một chuỗi văn bản Kỳ Môn cho phản hồi công khai (tuyến tính O(n))."""
    if (
        "đàm liên" not in text.lower()
        and "iron rule" not in text.lower()
        and "tr." not in text.lower()
        and "trang " not in text.lower()
    ):
        return text
    s = text
    # Dọn trích dẫn trong ngoặc kiểu `(Đàm Liên Chương II tr. 51–56)` trước (O(n) không lồng quantifier)
    if "đàm liên" in s.lower():
        s = _PARENTHETICAL_CITE_RE.sub("", s)
        s = _INLINE_PAGE_CITE_RE.sub("", s)
        for old, new in _TEXT_REPLACEMENTS:
            if old in s:
                s = s.replace(old, new)
    if "trang " in s.lower() or "tr." in s.lower():
        s = _BARE_PAGE_CITE_RE.sub("", s)
    if "iron rule" in s.lower():
        for old, new in (("Iron Rule #4", "nguyên tắc đọc đồng dạng"), ("Iron Rule", "nguyên tắc đọc đồng dạng")):
            if old in s:
                s = s.replace(old, new)
    s = re.sub(r"\(\s*,\s*", "(", s)
    s = re.sub(r",\s*\)", ")", s)
    s = re.sub(r"\(\s*\)", "", s)
    s = re.sub(r"(?<=\S)\s+([.,;:])", r"\1", s)
    return re.sub(r"[ \t]{2,}", " ", s).strip()


def sanitize_ky_mon_public(obj: Any) -> Any:
    """Đệ quy làm sạch JSON trả ra cho khách ở các tuyến công khai `/api/ky-mon/*`."""
    if isinstance(obj, str):
        return sanitize_ky_mon_text(obj)
    if isinstance(obj, list):
        return [sanitize_ky_mon_public(x) for x in obj]
    if isinstance(obj, tuple):
        return [sanitize_ky_mon_public(x) for x in obj]
    if isinstance(obj, dict):
        out: dict[str, Any] = {}
        for k, v in obj.items():
            nk = _KEY_RENAMES.get(k, k)
            if k == "source_book" and isinstance(v, dict):
                out[nk] = {
                    sk: (
                        "Tổng hợp cổ thư Kỳ Môn"
                        if sk == "author"
                        else sanitize_ky_mon_public(sv)
                    )
                    for sk, sv in v.items()
                }
            else:
                out[nk] = sanitize_ky_mon_public(v)
        return out
    return obj
