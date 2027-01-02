# -*- coding: utf-8 -*-
"""Làm sạch tên sách hiện đại/nguồn non-PD/slug kho/số trang/video tại biên HTTP Tử Vi 3-layer.

Chỉ áp dụng ở ranh giới công khai (`api/tu_vi_3layer.py`), giữ nguyên dữ liệu trích dẫn
nội bộ trong `engine/tinh_hoa/` và `engine/tu_vi/`. Mọi regex đều tuyến tính O(n)
(thu gọn khoảng trắng trước khi lọc dấu câu) và lũy đẳng: clean(clean(x)) == clean(x).

Lưu ý an toàn ngữ nghĩa:
- KHÔNG thay tên sao chính tinh "Thiên Lương" trong lời đọc (chỉ thay trong khe nguồn trích dẫn).
- KHÔNG thay từ tiếng Việt bình dân viết thường ("bôn ba", "hàm số", "trung châu") trong lời đọc.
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

_DROP_KEYS: frozenset[str] = frozenset({
    "founder_verified",
    "iron_rule_warning",
    "book_corpus_id",
    "page_start",
    "page_end",
    "section_id",
})

# Khóa mà giá trị chuỗi (hoặc dict lồng trực tiếp dưới nó) là khe nguồn trích dẫn.
_SOURCE_DICT_KEYS: frozenset[str] = frozenset({
    "nguon",
    "source_ref",
    "source",
    "cho_trong",
    "citation",
    "sach",
    "phai",
})

# Quy tắc lọc chung áp dụng cả trong lời đọc lẫn khe nguồn (KHÔNG chạm sao Thiên Lương hay từ thường).
_GENERAL_NON_PD_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    # Mã kho nội bộ `tuvifull-*` và slug sách `sao_noi_dung` (đặt trước quy tắc chung để không lọt slug thô hay sót hậu tố `-2`).
    (re.compile(r"(?<![a-zA-Z0-9_-])tuvifull-trung-chau-phai-tu-vi-dau-so-dao-tao-sau-giao-trinh-ha-conve(?![a-zA-Z0-9_-])", re.IGNORECASE), "Hệ phái cổ truyền"),
    (re.compile(r"(?<![a-zA-Z0-9_-])tuvifull-tu-vi-dau-so-tuong-te(?![a-zA-Z0-9_-])", re.IGNORECASE), "Tử Vi Đẩu Số Tường Tế"),
    (re.compile(r"(?<![a-zA-Z0-9_-])tuvifull-luan-giai-cac-chinh-tinh(?![a-zA-Z0-9_-])", re.IGNORECASE), "Luận giải các chính tinh"),
    (re.compile(r"(?<![a-zA-Z0-9_-])tuvifull-tuvidausotoanthu-ban-full-dich(?![a-zA-Z0-9_-])", re.IGNORECASE), "Tử Vi Đẩu Số Toàn Thư"),
    (re.compile(r"(?<![a-zA-Z0-9_-])tuvifull-[a-z0-9_-]+", re.IGNORECASE), "Tư liệu Tử Vi"),
    (re.compile(r"(?<![a-zA-Z0-9_-])trung-chau-tu-vi-dau-so-2(?![a-zA-Z0-9_-])", re.IGNORECASE), "Hệ phái cổ truyền"),
    (re.compile(r"(?<![a-zA-Z0-9_-])tu-vi-ham-so(?![a-zA-Z0-9_-])", re.IGNORECASE), "Hệ quy chiếu cổ truyền"),
    (re.compile(r"(?<![a-zA-Z0-9_-])tu-vi-dau-so-toan-thu-vu-tai-luc(?![a-zA-Z0-9_-])", re.IGNORECASE), "Tử Vi Đẩu Số Toàn Thư (bản cổ)"),
    (re.compile(r"(?<![a-zA-Z0-9_-])tu-vi-nghiem-ly-toan-thu-thien-luong(?![a-zA-Z0-9_-])", re.IGNORECASE), "Hệ phái đối chiếu cổ truyền"),
    (re.compile(r"(?<![a-zA-Z0-9_-])tuvi-toan-thu-lht-zh(?![a-zA-Z0-9_-])", re.IGNORECASE), "Tử Vi Đẩu Số Toàn Thư (bản Hán)"),
    (re.compile(r"(?<![a-zA-Z0-9_-])can-chi-thong-luan(?![a-zA-Z0-9_-])", re.IGNORECASE), "Can Chi Thống Luận"),
    (re.compile(r"(?<![a-zA-Z0-9_-])ly-thuyet-tuong-so-hoang-tuan(?![a-zA-Z0-9_-])", re.IGNORECASE), "Tư liệu tướng số cổ truyền"),
    # Cụm đầy đủ kèm ngoặc tác giả / phụ chú đặt trước để tránh lặp từ kiểu "bản bản cổ truyền".
    (re.compile(r"\bcổ[ \t]+pháp[ \t]+Trung[ \t]{1,2}Châu\b", re.IGNORECASE), "cổ pháp truyền thống"),
    (re.compile(r"Tân[ \t]{1,2}Biên\s*\(\s*Vân[ \t]{1,2}Đằng[ \t]{1,2}Thái[ \t]{1,2}Thứ[ \t]{1,2}Lang\s*\)", re.IGNORECASE), "Tư liệu Tử Vi tổng hợp"),
    (re.compile(r"Trung[ \t]{1,2}Châu\s*\(\s*Vương[ \t]{1,2}Đình[ \t]{1,2}Ch[iỉ]\s*\)", re.IGNORECASE), "Hệ phái cổ truyền"),
    (re.compile(r"Trần[ \t]{1,2}Đoàn\s*\(\s*Toàn[ \t]{1,2}Thư\s*[—–-]\s*Vũ[ \t]{1,2}Tài[ \t]{1,2}Lục\s*\)", re.IGNORECASE), "Tử Vi Đẩu Số Toàn Thư (bản cổ)"),
    (re.compile(r"Trần[ \t]{1,2}Đoàn\s*\(\s*TVDSTT[^)]{0,40}\)", re.IGNORECASE), "Tử Vi Đẩu Số Toàn Thư (Q1–Q3)"),
    (re.compile(r"Trần[ \t]{1,2}Đoàn\s*\(\s*Vũ[ \t]{1,2}Tài[ \t]{1,2}Lục\s*\)", re.IGNORECASE), "Tử Vi Đẩu Số Toàn Thư (bản cổ)"),
    (re.compile(r"Cụ[ \t]{1,2}Thiên[ \t]{1,2}Lương\s*\(\s*Nghiệm[ \t]{1,2}Lý\s*\)", re.IGNORECASE), "Hệ phái đối chiếu cổ truyền"),
    (re.compile(r"Hàm[ \t]{1,2}Số\s*\(\s*Nguyễn[ \t]{1,2}Phát[ \t]{1,2}Lộc\s*\)", re.IGNORECASE), "Hệ quy chiếu cổ truyền"),
    (re.compile(r"Toàn[ \t]{1,2}Thư\s*\(\s*bản[ \t]{1,2}phiên[ \t]{1,2}âm[^)]{0,40}\)", re.IGNORECASE), "Tử Vi Đẩu Số Toàn Thư"),
    (re.compile(r"Tử[ \t]{1,2}Vi[ \t]{1,2}Nghiệm[ \t]{1,2}Lý[ \t]{1,2}Toàn[ \t]{1,2}Thư", re.IGNORECASE), "tài liệu tham khảo Tử Vi"),
    (re.compile(r"Tử[ \t]{1,2}Vi[ \t]{1,2}Bôn[ \t]{1,2}Ba(?:\s*\([^)]{0,40}\))?", re.IGNORECASE), "Tổng hợp thực hành hiện đại"),
    (re.compile(r"Huy[ \t]{1,2}Tuấn[ \t]{1,2}Tử[ \t]{1,2}Vi(?:\s*\([^)]{0,60}\))?", re.IGNORECASE), "Tổng hợp cách cục cổ truyền"),
    (re.compile(r"Nguyệt[ \t]{1,2}Đồ[ \t]{1,2}Số[ \t]{1,2}Mệnh(?:\s*\([^)]{0,40}\))?", re.IGNORECASE), "Tổng hợp thực hành"),
    (re.compile(r"Tử[ \t]{1,2}Vi[ \t]{1,2}Đẩu[ \t]{1,2}Số[ \t]{1,2}Tân[ \t]{1,2}Biên", re.IGNORECASE), "Tư liệu Tử Vi tổng hợp"),
    (re.compile(r"Trung[ \t]{1,2}Châu[ \t]{1,2}Tử[ \t]{1,2}Vi[ \t]{1,2}Đẩu[ \t]{1,2}Số", re.IGNORECASE), "Hệ phái cổ truyền"),
    (re.compile(r"Tử[ \t]{1,2}Vi[ \t]{1,2}Đẩu[ \t]{1,2}Số[ \t]{1,2}Phú[ \t]{1,2}Giải", re.IGNORECASE), "tài liệu tham khảo Tử Vi"),
    (re.compile(r"Tử[ \t]{1,2}Vi[ \t]{1,2}(?:Hàm[ \t]{1,2}Số|Nghiệm[ \t]{1,2}Lý|Giảng[ \t]{1,2}Minh|Chỉ[ \t]{1,2}Nam|Áo[ \t]{1,2}Bí|Tinh[ \t]{1,2}Điển|\(Vô[ \t]{1,2}Long\))", re.IGNORECASE), "tài liệu tham khảo Tử Vi"),
    (re.compile(r"Muốn[ \t]{1,2}Luận[ \t]{1,2}Đoán[ \t]{1,2}Đúng[ \t]{1,2}Số[ \t]{1,2}Tử[ \t]{1,2}Vi", re.IGNORECASE), "tài liệu tham khảo Tử Vi"),
    (re.compile(r"Vân[ \t]{1,2}Đằng[ \t]{1,2}Thái[ \t]{1,2}Thứ[ \t]{1,2}Lang", re.IGNORECASE), "tác giả tư liệu tổng hợp"),
    (re.compile(r"Thái[ \t]{1,2}Thứ[ \t]{1,2}Lang", re.IGNORECASE), "tác giả tư liệu tổng hợp"),
    (re.compile(r"Vương[ \t]{1,2}Đình[ \t]{1,2}Ch[iỉ](?!\w)", re.IGNORECASE), "tác giả hệ phái cổ truyền"),
    (re.compile(r"Nguyễn[ \t]{1,2}Phát[ \t]{1,2}Lộc", re.IGNORECASE), "tác giả hệ quy chiếu cổ truyền"),
    (re.compile(r"\bbản[ \t]{1,2}Vũ[ \t]{1,2}Tài[ \t]{1,2}Lục\b", re.IGNORECASE), "bản cổ truyền"),
    (re.compile(r"\bVũ[ \t]{1,2}Tài[ \t]{1,2}Lục\b", re.IGNORECASE), "bản cổ truyền"),
    (re.compile(r"Lê[ \t]{1,2}Văn[ \t]{1,2}Sửu", re.IGNORECASE), "tài liệu tham khảo hiện đại"),
    (re.compile(r"Cụ[ \t]{1,2}Thiên[ \t]{1,2}Lương", re.IGNORECASE), "Hệ phái đối chiếu cổ truyền"),
    # Phân biệt hoa/thường để không sửa nhầm từ tiếng Việt bình dân ("bôn ba", "hàm số", "trung châu").
    (re.compile(r"\bTrung[ \t]{1,2}Châu[ \t]{1,2}phái\b"), "Hệ phái cổ truyền"),
    (re.compile(r"«Trung[ \t]{1,2}Châu»"), "«Hệ phái cổ truyền»"),
    (re.compile(r"«Tân[ \t]{1,2}Biên»"), "«Tư liệu Tử Vi tổng hợp»"),
    (re.compile(r"«Hàm[ \t]{1,2}Số»"), "«Hệ quy chiếu cổ truyền»"),
    (re.compile(r"«Bôn[ \t]{1,2}Ba»"), "«Tổng hợp thực hành hiện đại»"),
    (re.compile(r"«Nguyệt[ \t]{1,2}Đồ»"), "«Tổng hợp thực hành»"),
    (re.compile(r"«Huy[ \t]{1,2}Tuấn»"), "«Tổng hợp cách cục cổ truyền»"),
    (re.compile(r"\bTân[ \t]{1,2}Biên\b"), "Tư liệu Tử Vi tổng hợp"),
    (re.compile(r"\bTrung[ \t]?Châu\b"), "Hệ phái cổ truyền"),
    (re.compile(r"\bHàm[ \t]?Số\b"), "Hệ quy chiếu cổ truyền"),
    (re.compile(r"\bBôn[ \t]?Ba\b"), "Tổng hợp thực hành hiện đại"),
    (re.compile(r"\bHuy[ \t]?Tuấn\b"), "Tổng hợp cách cục cổ truyền"),
    (re.compile(r"\bNguyệt[ \t]{1,2}Đồ\b"), "Tổng hợp thực hành"),
    (re.compile(r"\bTVDSTT\b"), "Toàn Thư"),
    # Thu gọn khoảng trắng trước khi chạy regex để chặn triệt để O(n²) trên chuỗi toàn khoảng trắng.
    (re.compile(r"(?:[,;·—–-][ \t]?|[ \t])?\bvideo(?:[ \t]số)?[ \t]?\d+\b", re.IGNORECASE), ""),
    (re.compile(r"(?:[,;·—–-][ \t]?|[ \t])?\bquyển[ \t]?\d+(?:[ \t]?,[ \t]?(?:trang(?:[ \t](?:in|tệp))?|tr\.)[ \t]?\d+(?:[ \t]?[–-][ \t]?\d+)?)?", re.IGNORECASE), ""),
    (re.compile(r"(?:[,;·—–-][ \t]?|[ \t])?\b(?:trang(?:[ \t](?:in|tệp))?|tr\.)[ \t]?\d+(?:[ \t]?[–-][ \t]?\d+)?", re.IGNORECASE), ""),
    # Chỉ xóa "Nghiệm Lý" khi viết hoa như tên sách.
    (re.compile(r"[ \t]?\bNghiệm[ \t]Lý\b"), ""),
)

# Nhãn ngắn chỉ áp dụng bên trong khe nguồn trích dẫn (`nguon`, `phai`, `cho_trong`, `citation`, `sach`, `schools_summary`).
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
    # Xóa "phần II", "phần 2", "p7-10", "p7, p154" và mã atom nội bộ (tlnl/tdts) chỉ trong khe nguồn trích dẫn.
    (re.compile(r"(?:[,;·—–-][ \t]?|[ \t])?\bphần[ \t](?:[IVX]+|\d+)\b", re.IGNORECASE), ""),
    (re.compile(r"(?:[,;·—–-][ \t]?|[ \t])?\bp\d{1,4}(?:[ \t]?[–-][ \t]?\d{1,4})?(?:[ \t]?,[ \t]?p\d{1,4}(?:[ \t]?[–-][ \t]?\d{1,4})?)*\b"), ""),
    (re.compile(r"[ \t]?\((?:atoms|mục tư liệu)[ \t](?:tlnl|tdts)\.[A-Za-z0-9.-]+\)", re.IGNORECASE), ""),
    (re.compile(r"(?:[ \t])?(?:atoms|mục tư liệu)[ \t](?:tlnl|tdts)\.[A-Za-z0-9.-]+", re.IGNORECASE), ""),
    (re.compile(r"\b(?:tlnl|tdts)\.[A-Za-z0-9.-]+", re.IGNORECASE), ""),
)

_EMPTY_PARENS_RE = re.compile(r"\([ \t]*\)")
_MULTI_SPACE_RE = re.compile(r"[ \t]{2,}")
_SPACE_PUNCT_RE = re.compile(r"[ \t]([,;:])")
# Ca 401: sửa lỗi OCR 'văn niên' -> 'vãn niên' (giữ hoa/thường và gom khoảng trắng/xuống dòng),
# nhưng bỏ qua 'lịch văn niên' (trong kho sách thực chất là OCR của 'lịch vạn niên').
_VAN_NIEN_OCR_RE = re.compile(r"(?<!\w)(văn)\s+(niên)(?!\w)", re.IGNORECASE)
_LICH_PREFIX_RE = re.compile(r"(?<!\w)lịch\s+$", re.IGNORECASE)
# Biên HTTP công khai 3-layer: đổi nhãn phong kiến 'Nô Bộc' sang 'Cộng sự' (không đụng loi_de/dong_dang nội bộ),
# nhưng giữ nguyên câu giải thích nguồn gốc từ vựng lịch sử ("Nô bộc trong từ ngữ phong kiến là...").
_NO_BOC_LABEL_RE = re.compile(r"(?<!\w)nô\s+bộc(?!\w)", re.IGNORECASE)
_NO_BOC_GLOSSARY_SUFFIX_RE = re.compile(r"^\s+trong\s+từ\s+(?:ngữ|cổ)\s+phong\s+kiến\b", re.IGNORECASE)


def _replace_no_boc_label(m: re.Match[str]) -> str:
    tail = m.string[m.end() : m.end() + 40]
    if _NO_BOC_GLOSSARY_SUFFIX_RE.match(tail):
        return m.group(0)
    return "CỘNG SỰ" if m.group(0).isupper() else "Cộng sự"


def _replace_van_nien_ocr(m: re.Match[str]) -> str:
    prefix = m.string[max(0, m.start() - 32) : m.start()]
    if _LICH_PREFIX_RE.search(prefix):
        return m.group(0)
    van, nien = m.group(1), m.group(2)
    van_fixed = "VÃN" if van.isupper() else ("Vãn" if van[0].isupper() else "vãn")
    return f"{van_fixed} {nien}"


# Ca 409: sửa lỗi OCR rụng 'tĩ' trong ngoặc kép ghép cặp ("động" mà không nên "nh" / Liêm Trinh là "nh").
_TINH_NH_OCR_RE = re.compile(r'("nh"|\'nh\'|“nh”|‘nh’)')
_TINH_NH_PREFIX_RE = re.compile(r"(?<!\w)(?:mà\s+)?không\s+nên\s+$", re.IGNORECASE)
_DONG_QUOTED_RE = re.compile(r'(?:"động"|\'động\'|“động”|‘động’)', re.IGNORECASE)


def _replace_tinh_nh_ocr(m: re.Match[str]) -> str:
    token = m.group(1)
    open_q, close_q = token[0], token[-1]
    prefix = m.string[max(0, m.start() - 24) : m.start()]
    window = m.string[max(0, m.start() - 60) : min(len(m.string), m.end() + 60)]
    if _TINH_NH_PREFIX_RE.search(prefix) or _DONG_QUOTED_RE.search(window):
        return f"{open_q}tĩnh{close_q}"
    return token


def fix_tinh_ocr(text: str) -> str:
    """Sửa lỗi OCR rụng 'tĩ' trong '"nh"' / '“nh”' ghép cặp -> '"tĩnh"' / '“tĩnh”', tuyến tính O(n)."""
    return _TINH_NH_OCR_RE.sub(_replace_tinh_nh_ocr, text)


def fix_van_nien_ocr(text: str) -> str:
    """Sửa lỗi OCR 'văn niên' -> 'vãn niên' (giữ hoa/thường, trừ 'lịch văn niên'), tuyến tính O(n)."""
    return _VAN_NIEN_OCR_RE.sub(_replace_van_nien_ocr, text)


def clean_tu_vi_3layer_text(text: str, *, is_source_field: bool = False) -> str:
    """Làm sạch tên sách non-PD / video / số trang trên một chuỗi văn bản Tử Vi 3-layer."""
    out = _MULTI_SPACE_RE.sub(" ", unicodedata.normalize("NFC", text))
    out = fix_van_nien_ocr(out)
    out = fix_tinh_ocr(out)
    out = _NO_BOC_LABEL_RE.sub(_replace_no_boc_label, out)
    for pat, repl in _GENERAL_NON_PD_RULES:
        out = pat.sub(repl, out)
    if is_source_field:
        for pat, repl in _SOURCE_ONLY_REPLACEMENTS:
            out = pat.sub(repl, out)
    out = _MULTI_SPACE_RE.sub(" ", out)
    out = _EMPTY_PARENS_RE.sub("", out)
    out = _MULTI_SPACE_RE.sub(" ", out)
    # Thu gọn khoảng trắng trước nên chỉ cần 1 ký tự `[ \t]` — đảm bảo O(n) tuyệt đối.
    out = _SPACE_PUNCT_RE.sub(r"\1", out)
    return out.strip(" ,;·—–-") if is_source_field else out.strip()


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


def sanitize_tu_vi_3layer_public(
    obj: Any,
    *,
    _field: str = "",
    _in_source: bool = False,
) -> Any:
    """Đệ quy làm sạch toàn bộ payload công khai `/api/tu-vi/3-layer/from-birth`."""
    from engine.tu_vi.ngu_uan import sanitize_public_text

    if isinstance(obj, str):
        cleaned = sanitize_public_text(obj)
        return clean_tu_vi_3layer_text(cleaned, is_source_field=_in_source)

    if isinstance(obj, list):
        cleaned_list = [
            sanitize_tu_vi_3layer_public(x, _field=_field, _in_source=_in_source)
            for x in obj
        ]
        if _field in ("nguon", "phai"):
            return _dedupe_str_list(cleaned_list)
        return cleaned_list

    if isinstance(obj, dict):
        out: dict[str, Any] = {}
        for k, v in obj.items():
            if k in _DROP_KEYS:
                continue
            if k == "schools_summary" and isinstance(v, dict):
                out[k] = {
                    sc: PUBLIC_SCHOOL_LABELS.get(sc, clean_tu_vi_3layer_text(str(lbl), is_source_field=True))
                    for sc, lbl in v.items()
                }
                continue
            target_k = "goc_nhin" if k == "paradigm" else k
            # Chỉ lan truyền ngữ cảnh nguồn xuống con trực tiếp của _SOURCE_DICT_KEYS,
            # tuyệt đối không ép các trường lời đọc (y, vi_sao, text) trong dong_dang.
            child_in_source = (k in _SOURCE_DICT_KEYS) or (_in_source and k not in ("y", "vi_sao", "text", "noi_dung"))
            out[target_k] = sanitize_tu_vi_3layer_public(v, _field=k, _in_source=child_in_source)
        return out

    return obj
