# -*- coding: utf-8 -*-
"""Bộ làm sạch đầu ra công khai cho các tuyến HTTP Kỳ Môn Độn Giáp.

Giữ nguyên dữ liệu đối chiếu nội bộ trong `engine/ky_mon/*.py` (phục vụ kiểm thử đơn vị sẵn có),
nhưng loại bỏ tên tác giả hiện đại (`Đàm Liên`), đường dẫn/khóa chứa `dam-lien`, số trang/chương
sách in (`tr. XX`, `trang XX`, `Chương I/II`) và nhãn nội bộ (`Iron Rule`) trước khi trả JSON.

Mọi thao tác chuỗi chạy tuyến tính `O(n)` (không dùng regex chồng khoảng trắng chống ReDoS).
"""
from __future__ import annotations

import re
from typing import Any

# Regex neo không chồng quantifier khoảng trắng (`[ \t]` không lồng vào `[^\s]` / nhóm lặp)
_PAGE_CITE_RE = re.compile(
    r"(?:tr\.|trang)[ \t]+\d+(?:[ \t]*[–-][ \t]*\d+)?",
    re.IGNORECASE,
)
_CHUONG_CITE_RE = re.compile(
    r"Chương[ \t]+(?:[IVX]+|\d+)(?:,[ \t]*\d+)*",
    re.IGNORECASE,
)
_PHRASE_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("(không có việc nào thuận theo Đàm Liên)", "(không có việc nào thuận theo cổ thư)"),
    ("theo hệ Đàm Liên", "theo hệ cổ truyền"),
    ("theo sách Đàm Liên", "theo cổ thư Kỳ Môn"),
    ("Theo sách Đàm Liên:", "Theo cổ thư Kỳ Môn:"),
    ("theo Đàm Liên (sách tham chiếu)", "theo khảo cứu cổ điển"),
    ("Theo Đàm Liên (sách tham chiếu)", "Theo khảo cứu cổ điển"),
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
)
_KEY_RENAMES = {
    "paradigm": "goc_nhin",
    "paradigm_alignment": "goc_nhin_dong_dieu",
    "cuu_tinh_note_dam_lien": "cuu_tinh_note",
    "dam_lien_quote": "trich_dan_co_thu",
}
_DAM_LIEN_CI_RE = re.compile(r"đàm[ \t]+liên", re.IGNORECASE)
_IRON_RULE_CI_RE = re.compile(r"iron[ \t]+rule(?:[ \t]*#\d+)?", re.IGNORECASE)
_SENTENCE_LOWER_RE = re.compile(r"([.!?][ \t]+)cổ thư Kỳ Môn")
_EMPTY_PAREN_RE = re.compile(r"\([,; \t]*\)")
_LEADING_COMMA_PAREN_RE = re.compile(r"\([,; \t]+")
_TRAILING_COMMA_PAREN_RE = re.compile(r"(?<![,; \t])[,; \t]+\)")
_SPACE_BEFORE_PUNCT_RE = re.compile(r"(?<=\S)[ \t]+([.,;:])")
_MULTI_SPACE_RE = re.compile(r"[ \t]{2,}")


def _strip_dam_lien_inline_parens(text: str) -> str:
    """Quét cặp ngoặc tuyến tính O(n): chỉ bỏ vế trích `Đàm Liên` / `tr. XX` trong ngoặc, giữ vế khác."""
    if "(" not in text or ")" not in text:
        return text
    out: list[str] = []
    pos = 0
    n = len(text)
    while pos < n:
        open_idx = text.find("(", pos)
        if open_idx == -1:
            out.append(text[pos:])
            break
        close_idx = text.find(")", open_idx + 1)
        if close_idx == -1:
            out.append(text[pos:])
            break
        inner = text[open_idx + 1 : close_idx]
        inner_low = inner.lower()
        if "đàm liên" in inner_low or "trang " in inner_low or "tr. " in inner_low or "tr." in inner_low:
            # Nếu cả ngoặc chỉ là trích dẫn (vd "(Đàm Liên Chương II tr. 51–56)", "(trang 42)") thì bỏ cả ngoặc
            stripped = _DAM_LIEN_CI_RE.sub("", inner)
            stripped = _PAGE_CITE_RE.sub("", stripped)
            stripped = _CHUONG_CITE_RE.sub("", stripped)
            stripped = stripped.strip(" ,;–-·")
            if not stripped:
                out.append(text[pos:open_idx])
            else:
                # Giữ lại vế thông tin khác trong ngoặc (vd "xem thêm ..., thuộc Kim")
                cleaned_inner = re.sub(r"xem[ \t]+thêm[ \t]*[,;]*", "", stripped, flags=re.IGNORECASE).strip(" ,;–-·")
                out.append(text[pos : open_idx + 1])
                out.append(cleaned_inner)
                out.append(")")
        else:
            out.append(text[pos : close_idx + 1])
        pos = close_idx + 1
    return "".join(out)


def sanitize_ky_mon_text(text: str) -> str:
    """Làm sạch một chuỗi văn bản Kỳ Môn cho phản hồi công khai (tuyến tính O(n))."""
    low = text.lower()
    if (
        "đàm liên" not in low
        and "dam-lien" not in low
        and "iron rule" not in low
        and "tr." not in low
        and "trang " not in low
        and "chương " not in low
    ):
        return text
    s = text
    # Thay trước các cụm đặc biệt phải bảo toàn ngữ nghĩa (như "(không có việc nào thuận theo Đàm Liên)")
    for old, new in _PHRASE_REPLACEMENTS:
        if old in s:
            s = s.replace(old, new)
    # Quét ngoặc tuyến tính O(n) — chỉ bỏ phần trích dẫn, giữ nội dung khác trong ngoặc
    if "(" in s and ")" in s:
        s = _strip_dam_lien_inline_parens(s)
    # Xử lý phần còn lại ngoài ngoặc (không phân biệt hoa/thường)
    s_low = s.lower()
    if "đàm liên" in s_low:
        s = _DAM_LIEN_CI_RE.sub("cổ thư Kỳ Môn", s)
    if "tr." in s_low or "trang " in s_low:
        s = _PAGE_CITE_RE.sub("", s)
    if "chương " in s_low:
        s = _CHUONG_CITE_RE.sub("", s)
    if "iron rule" in s_low:
        s = _IRON_RULE_CI_RE.sub("nguyên tắc đọc đồng dạng", s)
    s = s.replace("(sách tham chiếu)", "")
    s = _LEADING_COMMA_PAREN_RE.sub("(", s)
    s = _TRAILING_COMMA_PAREN_RE.sub(")", s)
    s = _EMPTY_PAREN_RE.sub("", s)
    s = _SPACE_BEFORE_PUNCT_RE.sub(r"\1", s)
    s = _MULTI_SPACE_RE.sub(" ", s)
    s = _SENTENCE_LOWER_RE.sub(r"\1Cổ thư Kỳ Môn", s)
    return s.strip()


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
                sb: dict[str, Any] = {}
                for sk, sv in v.items():
                    if sk in ("restoration_path", "publisher", "pages"):
                        continue
                    nsk = _KEY_RENAMES.get(sk, sk)
                    if sk == "author":
                        sb[nsk] = "Tổng hợp cổ thư Kỳ Môn"
                    elif sk == "restoration_status" and isinstance(sv, str):
                        sb[nsk] = sanitize_ky_mon_public(sv).replace("(bìa, lời nói đầu và)", "(bìa và lời nói đầu)")
                    else:
                        sb[nsk] = sanitize_ky_mon_public(sv)
                out[nk] = sb
            else:
                out[nk] = sanitize_ky_mon_public(v)
        return out
    return obj
