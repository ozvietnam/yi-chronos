# -*- coding: utf-8 -*-
"""Làm sạch tên sách hiện đại/nguồn non-PD/số trang/video tại biên HTTP Tử Vi 3-layer.

Chỉ áp dụng ở ranh giới công khai (`api/tu_vi_3layer.py`), giữ nguyên dữ liệu trích dẫn
nội bộ trong `engine/tinh_hoa/` và `engine/tu_vi/`. Mọi regex đều tuyến tính O(n) và
bảo đảm tính lũy đẳng: clean(clean(x)) == clean(x).

Lưu ý an toàn ngữ nghĩa: KHÔNG thay tên sao chính tinh "Thiên Lương" trong lời đọc —
chỉ trung tính hóa nhãn "Thiên Lương" khi nằm trong ngữ cảnh nguồn trích dẫn (`nguon`,
`schools_summary`, `dong_dang`, hoặc cụm "Cụ Thiên Lương" / "Nghiệm Lý").
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any

# Nhãn công khai cho 10 mã phái trong `engine/tu_vi/cross_school.SCHOOL_NAMES` (giữ nguyên khóa dict).
PUBLIC_SCHOOL_LABELS: dict[str, str] = {
    "toan_thu_han": "Toàn Thư (dịch từ chữ Hán)",
    "tan_bien": "Tư liệu Tử Vi tổng hợp",
    "trung_chau": "Hệ phái cổ truyền",
    "tran_doan": "Tử Vi Đẩu Số Toàn Thư (bản cổ)",
    "tran_doan_zh": "Tử Vi Đẩu Số Toàn Thư (Q1–Q3)",
    "thien_luong": "Hệ phái đối chiếu cổ truyền",
    "ham_so": "Hệ quy chiếu cổ truyền",
    "tu_vi_bon_ba": "Tổng hợp thực hành hiện đại",
    "tu_vi_huy_tuan": "Tổng hợp cách cục cổ truyền",
    "nguyet_do_so_menh": "Tổng hợp thực hành",
}

# Ánh xạ thẳng nhãn ngắn trong trường `nguon` / `dong_dang` (chỉ áp dụng cho khe nguồn trích dẫn).
_SOURCE_ONLY_REPLACEMENTS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bCụ[ \t]{1,2}Thiên[ \t]{1,2}Lương(?:\s*\([^)]{0,40}\))?", re.IGNORECASE), "Hệ phái đối chiếu cổ truyền"),
    (re.compile(r"\bThiên[ \t]{1,2}Lương\b"), "Hệ phái đối chiếu cổ truyền"),
    (re.compile(r"\bHàm[ \t]{1,2}Số\b"), "Hệ quy chiếu cổ truyền"),
    (re.compile(r"\bBôn[ \t]{1,2}Ba\b"), "Tổng hợp thực hành hiện đại"),
    (re.compile(r"\bNguyệt[ \t]{1,2}Đồ\b"), "Tổng hợp thực hành"),
    (re.compile(r"\bHuy[ \t]{1,2}Tuấn\b"), "Tổng hợp cách cục cổ truyền"),
    (re.compile(r"\bTân[ \t]{1,2}Biên\b"), "Tư liệu Tử Vi tổng hợp"),
    (re.compile(r"\bTrung[ \t]{1,2}Châu\b"), "Hệ phái cổ truyền"),
    (re.compile(r"\bTrần[ \t]{1,2}Đoàn\s*\(\s*Vũ[ \t]{1,2}Tài[ \t]{1,2}Lục\s*\)", re.IGNORECASE), "Tử Vi Đẩu Số Toàn Thư (bản cổ)"),
)

# Quy tắc lọc chung áp dụng cả trong lời đọc lẫn khe nguồn (tuyệt đối không chạm tên sao Thiên Lương).
_GENERAL_NON_PD_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"Tân[ \t]{1,2}Biên\s*\(\s*Vân[ \t]{1,2}Đằng[ \t]{1,2}Thái[ \t]{1,2}Thứ[ \t]{1,2}Lang\s*\)", re.IGNORECASE), "Tư liệu Tử Vi tổng hợp"),
    (re.compile(r"Trung[ \t]{1,2}Châu\s*\(\s*Vương[ \t]{1,2}Đình[ \t]{1,2}Chi\s*\)", re.IGNORECASE), "Hệ phái cổ truyền"),
    (re.compile(r"Trần[ \t]{1,2}Đoàn\s*\(\s*Toàn[ \t]{1,2}Thư\s*[—–-]\s*Vũ[ \t]{1,2}Tài[ \t]{1,2}Lục\s*\)", re.IGNORECASE), "Tử Vi Đẩu Số Toàn Thư (bản cổ)"),
    (re.compile(r"Trần[ \t]{1,2}Đoàn\s*\(\s*TVDSTT[^)]{0,40}\)", re.IGNORECASE), "Tử Vi Đẩu Số Toàn Thư (Q1–Q3)"),
    (re.compile(r"Trần[ \t]{1,2}Đoàn\s*\(\s*Vũ[ \t]{1,2}Tài[ \t]{1,2}Lục\s*\)", re.IGNORECASE), "Tử Vi Đẩu Số Toàn Thư (bản cổ)"),
    (re.compile(r"Cụ[ \t]{1,2}Thiên[ \t]{1,2}Lương\s*\(\s*Nghiệm[ \t]{1,2}Lý\s*\)", re.IGNORECASE), "Hệ phái đối chiếu cổ truyền"),
    (re.compile(r"Hàm[ \t]{1,2}Số\s*\(\s*Nguyễn[ \t]{1,2}Phát[ \t]{1,2}Lộc\s*\)", re.IGNORECASE), "Hệ quy chiếu cổ truyền"),
    (re.compile(r"Tử[ \t]{1,2}Vi[ \t]{1,2}Bôn[ \t]{1,2}Ba(?:\s*\([^)]{0,40}\))?", re.IGNORECASE), "Tổng hợp thực hành hiện đại"),
    (re.compile(r"Huy[ \t]{1,2}Tuấn[ \t]{1,2}Tử[ \t]{1,2}Vi(?:\s*\([^)]{0,60}\))?", re.IGNORECASE), "Tổng hợp cách cục cổ truyền"),
    (re.compile(r"Nguyệt[ \t]{1,2}Đồ[ \t]{1,2}Số[ \t]{1,2}Mệnh(?:\s*\([^)]{0,40}\))?", re.IGNORECASE), "Tổng hợp thực hành"),
    (re.compile(r"Tử[ \t]{1,2}Vi[ \t]{1,2}Đẩu[ \t]{1,2}Số[ \t]{1,2}Tân[ \t]{1,2}Biên", re.IGNORECASE), "Tư liệu Tử Vi tổng hợp"),
    (re.compile(r"Trung[ \t]{1,2}Châu[ \t]{1,2}Tử[ \t]{1,2}Vi[ \t]{1,2}Đẩu[ \t]{1,2}Số", re.IGNORECASE), "Hệ phái cổ truyền"),
    (re.compile(r"Tử[ \t]{1,2}Vi[ \t]{1,2}(?:Hàm[ \t]{1,2}Số|Nghiệm[ \t]{1,2}Lý|Giảng[ \t]{1,2}Minh|Chỉ[ \t]{1,2}Nam|\(Vô[ \t]{1,2}Long\))", re.IGNORECASE), "tài liệu tham khảo Tử Vi"),
    (re.compile(r"Vân[ \t]{1,2}Đằng[ \t]{1,2}Thái[ \t]{1,2}Thứ[ \t]{1,2}Lang", re.IGNORECASE), "tác giả tư liệu tổng hợp"),
    (re.compile(r"Thái[ \t]{1,2}Thứ[ \t]{1,2}Lang", re.IGNORECASE), "tác giả tư liệu tổng hợp"),
    (re.compile(r"Vương[ \t]{1,2}Đình[ \t]{1,2}Chi", re.IGNORECASE), "tác giả hệ phái cổ truyền"),
    (re.compile(r"Nguyễn[ \t]{1,2}Phát[ \t]{1,2}Lộc", re.IGNORECASE), "tác giả hệ quy chiếu cổ truyền"),
    (re.compile(r"Vũ[ \t]{1,2}Tài[ \t]{1,2}Lục", re.IGNORECASE), "bản cổ truyền"),
    (re.compile(r"Lê[ \t]{1,2}Văn[ \t]{1,2}Sửu", re.IGNORECASE), "tài liệu tham khảo hiện đại"),
    (re.compile(r"Cụ[ \t]{1,2}Thiên[ \t]{1,2}Lương", re.IGNORECASE), "Hệ phái đối chiếu cổ truyền"),
    (re.compile(r"Trung[ \t]{1,2}Châu(?:\s+phái)?", re.IGNORECASE), "Hệ phái cổ truyền"),
    (re.compile(r"\bTân[ \t]{1,2}Biên\b", re.IGNORECASE), "Tư liệu Tử Vi tổng hợp"),
    (re.compile(r"\bBôn[ \t]{1,2}Ba\b", re.IGNORECASE), "Tổng hợp thực hành hiện đại"),
    (re.compile(r"\bNguyệt[ \t]{1,2}Đồ\b", re.IGNORECASE), "Tổng hợp thực hành"),
    (re.compile(r"\bHuy[ \t]{1,2}Tuấn\b", re.IGNORECASE), "Tổng hợp cách cục cổ truyền"),
    (re.compile(r"\bHàm[ \t]{1,2}Số\b", re.IGNORECASE), "Hệ quy chiếu cổ truyền"),
    (re.compile(r"\bTVDSTT\b"), "Toàn Thư"),
    (re.compile(r",\s*video(?:\s+số)?\s*\d+", re.IGNORECASE), ""),
    (re.compile(r"\bvideo(?:\s+số)?\s*\d+", re.IGNORECASE), ""),
    (re.compile(r",\s*quyển\s*\d+(?:\s*,\s*(?:trang|tr\.)\s*\d+(?:\s*[–-]\s*\d+)?)?", re.IGNORECASE), ""),
    (re.compile(r",\s*(?:trang|tr\.)\s*\d+(?:\s*[–-]\s*\d+)?", re.IGNORECASE), ""),
    (re.compile(r"\(\s*(?:trang|tr\.)\s*\d+(?:\s*[–-]\s*\d+)?\s*\)", re.IGNORECASE), ""),
)

_EMPTY_PARENS_RE = re.compile(r"\(\s*\)")
_MULTI_SPACE_RE = re.compile(r"[ \t]{2,}")
_SPACE_PUNCT_RE = re.compile(r"\s+([,;:])")


def clean_tu_vi_3layer_text(text: str, *, is_source_field: bool = False) -> str:
    """Làm sạch tên sách non-PD / video / số trang trên một chuỗi văn bản Tử Vi 3-layer."""
    out = unicodedata.normalize("NFC", text)
    for pat, repl in _GENERAL_NON_PD_RULES:
        out = pat.sub(repl, out)
    if is_source_field:
        for pat, repl in _SOURCE_ONLY_REPLACEMENTS:
            out = pat.sub(repl, out)
    out = _EMPTY_PARENS_RE.sub("", out)
    out = _SPACE_PUNCT_RE.sub(r"\1", out)
    out = _MULTI_SPACE_RE.sub(" ", out)
    return out.strip(" ,;") if is_source_field else out.strip()


def _dedupe_str_list(items: list[Any]) -> list[Any]:
    seen: set[str] = set()
    out: list[Any] = []
    for item in items:
        if isinstance(item, str):
            val = item.strip()
            if not val or val in seen:
                continue
            seen.add(val)
            out.append(val)
        else:
            out.append(item)
    return out


def sanitize_tu_vi_3layer_public(obj: Any, *, _field: str = "") -> Any:
    """Đệ quy làm sạch toàn bộ payload công khai `/api/tu-vi/3-layer/from-birth`."""
    from engine.tu_vi.ngu_uan import sanitize_public_text

    if isinstance(obj, str):
        in_source = _field in ("nguon", "dong_dang", "source_ref", "source")
        cleaned = sanitize_public_text(obj)
        return clean_tu_vi_3layer_text(cleaned, is_source_field=in_source)

    if isinstance(obj, list):
        cleaned_list = [sanitize_tu_vi_3layer_public(x, _field=_field) for x in obj]
        if _field in ("nguon", "dong_dang"):
            return _dedupe_str_list(cleaned_list)
        return cleaned_list

    if isinstance(obj, dict):
        out: dict[str, Any] = {}
        for k, v in obj.items():
            if k in ("founder_verified", "iron_rule_warning"):
                continue
            if k == "schools_summary" and isinstance(v, dict):
                out[k] = {
                    sc: PUBLIC_SCHOOL_LABELS.get(sc, clean_tu_vi_3layer_text(str(lbl), is_source_field=True))
                    for sc, lbl in v.items()
                }
                continue
            target_k = "goc_nhin" if k == "paradigm" else k
            out[target_k] = sanitize_tu_vi_3layer_public(v, _field=k)
        return out

    return obj
