# -*- coding: utf-8 -*-
"""Làm sạch trích dẫn sách bản quyền hiện đại & số trang tại ranh giới công khai Bát Tự / Hà Lạc.

Chỉ áp dụng ở tầng API HTTP và PDF xuất công khai (giữ nguyên dữ liệu nội bộ trong engine để
không phá vỡ các bài kiểm thử đơn vị đối chiếu sách gốc). Mọi biểu thức chính quy đều tuyến tính O(n)
và phép làm sạch bảo đảm tính lũy đẳng: clean(clean(x)) == clean(x).
"""
from __future__ import annotations

import re
from typing import Any

_DROP_PUBLIC_KEYS: frozenset[str] = frozenset({"van_trang", "page", "pages"})

_RENAME_PUBLIC_KEYS: dict[str, str] = {
    "hoang_tuan_cross": "tham_khao_tuong_so",
}

# Mẫu thay thế không phân biệt hoa/thường, bắt cả biến thể dấu thanh ("hóa"/"hoá") & tên viết tắt.
# Thứ tự: cụm dài/đầy đủ trước → cụm ngắn sau. Toàn bộ tuyến tính O(n) (không lặp lồng).
_PLAIN_REGEXES: tuple[tuple[re.Pattern[str], str], ...] = (
    (
        re.compile(
            r"Thiệu\s{1,3}Vĩ\s{1,3}Hoa\s{0,2}&\s{0,2}Trần\s{1,3}Viên\s{0,2}[—–-]\s{0,2}(?:«)?Dự\s{1,3}đoán\s{1,3}(?:theo\s{1,3})?Tứ\s{1,3}trụ(?:»)?\s{0,2}"
            r"\(NXB\s{1,3}Văn\s{1,3}h(?:óa|oá|oa|òa|oà)\s{1,3}Thông\s{1,3}tin,\s{0,2}dịch\s{1,3}giả\s{1,3}Nguyễn\s{1,3}Văn\s{1,3}Mậu[^)]{0,40}\)",
            re.IGNORECASE,
        ),
        "Hệ quy chiếu Tứ Trụ cổ truyền",
    ),
    (re.compile(r"Thiệu\s{1,3}Vĩ\s{1,3}Hoa\s{0,2}&\s{0,2}Trần\s{1,3}Viên", re.IGNORECASE), "hệ quy chiếu Tứ Trụ"),
    (re.compile(r"NXB\s{1,3}Văn\s{1,3}h(?:óa|oá|oa|òa|oà)\s{1,3}Thông\s{1,3}tin", re.IGNORECASE), "tư liệu cổ truyền"),
    (re.compile(r"(?:dịch\s{1,3}giả\s{1,3})?Nguyễn\s{1,3}Văn\s{1,3}Mậu(?:\s{1,3}dịch)?", re.IGNORECASE), "bản dịch cổ truyền"),
    (re.compile(r"(?:,[ \t]{0,2})?\btái[ \t]{1,2}bản[ \t]{1,2}lần[ \t]{1,2}(?:thứ[ \t]{1,2})?\d{1,2}", re.IGNORECASE), ""),
    (re.compile(r"Thiệu\s{1,3}Vĩ\s{1,3}Hoa,?\s{0,2}«Dự\s{1,3}đoán\s{1,3}(?:theo\s{1,3})?Tứ\s{1,3}trụ»", re.IGNORECASE), "hệ quy chiếu Tứ Trụ"),
    (re.compile(r"Thiệu\s{1,3}Vĩ\s{1,3}Hoa,?\s{0,2}«Chu\s{1,3}Dịch\s{1,3}dự\s{1,3}đoán\s{1,3}học»", re.IGNORECASE), "hệ quy chiếu Chu Dịch"),
    (re.compile(r"Thiệu\s{1,3}Vĩ\s{1,3}Hoa", re.IGNORECASE), "hệ quy chiếu Tứ Trụ"),
    (re.compile(r"Trần\s{1,3}Viên", re.IGNORECASE), "hệ quy chiếu Tứ Trụ"),
    (re.compile(r"«?Dự\s{1,3}đoán\s{1,3}(?:theo\s{1,3})?Tứ\s{1,3}trụ»?", re.IGNORECASE), "hệ quy chiếu Tứ Trụ"),
    (re.compile(r"«?Dự\s{1,3}báo\s{1,3}theo\s{1,3}Tử\s{1,3}Bình»?", re.IGNORECASE), "hệ quy chiếu Tử Bình"),
    (re.compile(r"«?Chu\s{1,3}Dịch\s{1,3}dự\s{1,3}đoán\s{1,3}học»?", re.IGNORECASE), "hệ quy chiếu Chu Dịch"),
    (re.compile(r"Học\s{1,3}Năng,?\s{0,2}«Bát\s{1,3}Tự\s{1,3}Hà\s{1,3}Lạc\s{1,3}Lược\s{1,3}Khảo»(?:\s{0,2}\(Sài\s{1,3}Gòn,?\s{0,2}1974\))?", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"«?Bát\s{1,3}Tự\s{1,3}Hà\s{1,3}Lạc\s{1,3}Lược\s{1,3}Khảo»?", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"\(Sài\s{1,3}Gòn,?\s{0,2}1974\)", re.IGNORECASE), ""),
    (re.compile(r"\bHọc[ \t]{1,2}Năng\b"), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"Nguyễn\s{1,3}Hiến\s{1,3}Lê", re.IGNORECASE), "tư liệu tham khảo hiện đại"),
    (re.compile(r"\bNHL\b"), "hệ tham chiếu"),
    (re.compile(r"Xuân\s{1,3}Cang,?\s{0,2}«Tám\s{1,3}chữ\s{1,3}Hà\s{1,3}Lạc(?:\s{1,3}và\s{1,3}quỹ\s{1,3}đạo\s{1,3}đời\s{1,3}người)?»", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"Xuân\s{1,3}Cang(?:[ \t]{0,2}[—–-])?[ \t]{0,2}«?Bát\s{1,3}Tự\s{1,3}Hà\s{1,3}Lạc\s{1,3}(?:và|&)\s{1,3}Quỹ\s{1,3}Đạo\s{1,3}Đời\s{1,3}Người»?", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"Xuân\s{1,3}Cang\s{0,2}[—–-]\s{0,2}Tám\s{1,3}chữ\s{1,3}Hà\s{1,3}Lạc\s{1,3}và\s{1,3}quỹ\s{1,3}đạo\s{1,3}đời\s{1,3}người", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"«?Tám\s{1,3}chữ\s{1,3}Hà\s{1,3}Lạc(?:\s{1,3}và\s{1,3}quỹ\s{1,3}đạo\s{1,3}đời\s{1,3}người)?»?", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"«?Bát\s{1,3}Tự\s{1,3}Hà\s{1,3}Lạc\s{1,3}(?:và|&)\s{1,3}Quỹ\s{1,3}Đạo\s{1,3}Đời\s{1,3}Người»?", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"Xuân\s{1,3}Cang", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"Hoàng\s{1,3}Tuấn\s{0,2}[—–-]\s{0,2}Lý\s{1,3}Thuyết\s{1,3}Tượng\s{1,3}Số", re.IGNORECASE), "hệ quy chiếu Tượng Số"),
    (re.compile(r"Lý\s{1,3}Thuyết\s{1,3}Tượng\s{1,3}Số", re.IGNORECASE), "hệ quy chiếu Tượng Số"),
    (re.compile(r"Hoàng\s{1,3}Tuấn", re.IGNORECASE), "hệ quy chiếu Tượng Số"),
    (re.compile(r"(?:,[ \t]{0,2})?\bkèm[ \t]{1,2}số[ \t]{1,2}trang\b", re.IGNORECASE), ""),
)

# Regex số trang tuyến tính O(n) (tránh mọi lặp lồng & khoảng trắng không giới hạn).
_TR_RANGE_RE = re.compile(
    r"\btr\.?[ \t]{0,3}\d{1,4}(?:[ \t]{0,2}[-–][ \t]{0,2}\d{1,4})?"
    r"(?:[ \t]{0,2}[,;][ \t]{0,2}\d{1,4}(?:[ \t]{0,2}[-–][ \t]{0,2}\d{1,4})?){0,6}",
    re.IGNORECASE,
)
_P_PAGE_RE = re.compile(
    r"(?:^|(?<=[\s(\[,;—–]))p\.?[ \t]{0,2}\d{1,4}(?:[-–]\d{1,4})?(?=[)\]\s.,;:]|$)",
    re.IGNORECASE,
)
_TRANG_PAGE_RE = re.compile(
    r"\btrang[ \t]{1,3}\d{1,4}(?:[ \t]{0,2}[-–][ \t]{0,2}\d{1,4})?"
    r"(?:[ \t]{0,2},[ \t]{0,2}\d{1,4}){0,5}",
    re.IGNORECASE,
)
_EMPTY_PAREN_RE = re.compile(r"\([,;\s–-]{0,8}\)|\[[,;\s–-]{0,8}\]")
_MULTI_SPACE_RE = re.compile(r"[ \t]{2,}")
_PUNCT_SPACE_RE = re.compile(r"(?<=\S)[ \t]+([.,;:])")

_AUTHOR_TRIGGER_TOKS = (
    "thiệu", "trần viên", "dự đoán", "dự báo theo tử bình", "nxb", "nguyễn văn mậu",
    "tái bản", "xuân cang", "tám chữ hà lạc", "bát tự hà lạc", "học năng",
    "sài gòn", "nguyễn hiến lê", "nhl", "hoàng tuấn", "tượng số", "chu dịch dự đoán",
    "kèm số trang",
)

_DEDUP_PHRASES: tuple[tuple[str, str], ...] = (
    ("sách của hệ quy chiếu Tứ Trụ", "hệ quy chiếu Tứ Trụ"),
    ("hệ quy chiếu Tứ Trụ (hệ quy chiếu Tứ Trụ)", "hệ quy chiếu Tứ Trụ"),
    ("**hệ quy chiếu Tứ Trụ** (hệ quy chiếu Tứ Trụ)", "**hệ quy chiếu Tứ Trụ**"),
    ("«hệ quy chiếu Tượng Số» (hệ quy chiếu Tượng Số)", "«hệ quy chiếu Tượng Số»"),
    ("hệ quy chiếu Tứ Trụ — hệ quy chiếu Tứ Trụ", "hệ quy chiếu Tứ Trụ"),
    ("hệ quy chiếu Tứ Trụ hệ quy chiếu Tứ Trụ", "hệ quy chiếu Tứ Trụ"),
    ("hệ quy chiếu Hà Lạc cổ truyền (hệ quy chiếu Hà Lạc cổ truyền)", "hệ quy chiếu Hà Lạc cổ truyền"),
    ("hệ quy chiếu Tượng Số (hệ quy chiếu Tượng Số)", "hệ quy chiếu Tượng Số"),
    ("hệ quy chiếu Tứ Trụ, hệ quy chiếu Tứ Trụ", "hệ quy chiếu Tứ Trụ"),
    ("hệ quy chiếu Tứ Trụ · hệ quy chiếu Tứ Trụ", "hệ quy chiếu Tứ Trụ"),
    ("hệ quy chiếu Tượng Số — hệ quy chiếu Tượng Số", "hệ quy chiếu Tượng Số"),
    ("hệ quy chiếu Tượng Số, hệ quy chiếu Tượng Số", "hệ quy chiếu Tượng Số"),
    ("hệ quy chiếu Hà Lạc cổ truyền, hệ quy chiếu Hà Lạc cổ truyền", "hệ quy chiếu Hà Lạc cổ truyền"),
    ("hệ quy chiếu Hà Lạc cổ truyền · hệ quy chiếu Hà Lạc cổ truyền", "hệ quy chiếu Hà Lạc cổ truyền"),
    ("Hệ quy chiếu Tứ Trụ (tư liệu cổ truyền, bản dịch cổ truyền)", "Hệ quy chiếu Tứ Trụ"),
    ("hệ quy chiếu Tứ Trụ (tư liệu cổ truyền, bản dịch cổ truyền)", "hệ quy chiếu Tứ Trụ"),
    ("bản dịch cổ truyền dịch", "bản dịch cổ truyền"),
)


def _clean_once(text: str) -> str:
    s = text
    low = s.lower()
    if any(tok in low for tok in _AUTHOR_TRIGGER_TOKS):
        for pat, rep in _PLAIN_REGEXES:
            s = pat.sub(rep, s)
        low = s.lower()
    if "tr." in low or "tr " in low:
        # Không động vào tên riêng kiểu "Tr. Nguyễn" (mẫu chỉ khớp khi theo sau là chữ số).
        s = _TR_RANGE_RE.sub("", s)
    if "p" in low:
        s = _P_PAGE_RE.sub("", s)
    if "trang " in low:
        s = _TRANG_PAGE_RE.sub("", s)
    if "(" in s or "[" in s:
        s = _EMPTY_PAREN_RE.sub("", s)
        s = s.replace("( ", "(").replace(" )", ")").replace("(,", "(").replace(",)", ")")
        s = _EMPTY_PAREN_RE.sub("", s)
    s = _PUNCT_SPACE_RE.sub(r"\1", s)
    for old, new in _DEDUP_PHRASES:
        if old in s:
            s = s.replace(old, new)
    # Dọn dấu câu thừa sau khi gỡ số trang — chạy SAU _PUNCT_SPACE_RE nên không bao giờ thành mã chết.
    s = s.replace(",.", ".").replace(",;", ";").replace(",:", ":").replace(".,", ",")
    s = _MULTI_SPACE_RE.sub(" ", s).strip()
    return s


def clean_bat_tu_public_text(text: str) -> str:
    """Làm sạch tên tác giả/sách hiện đại, NXB, dịch giả và số trang; bảo đảm lũy đẳng O(n)."""
    if not text:
        return text
    cur = text
    for _ in range(4):
        nxt = _clean_once(cur)
        if nxt == cur:
            break
        cur = nxt
    return cur


def _should_drop_key(key: Any) -> bool:
    if not isinstance(key, str):
        return False
    return key == "trang" or key.startswith("trang_") or key in _DROP_PUBLIC_KEYS


def sanitize_bat_tu_public(obj: Any) -> Any:
    """Đệ quy làm sạch dict/list/str trả ra API công khai Bát Tự và Hà Lạc."""
    if isinstance(obj, str):
        return clean_bat_tu_public_text(obj)
    if isinstance(obj, list):
        return [sanitize_bat_tu_public(v) for v in obj]
    if isinstance(obj, dict):
        out: dict[Any, Any] = {}
        for k, v in obj.items():
            if _should_drop_key(k):
                continue
            new_key = _RENAME_PUBLIC_KEYS.get(k, k)
            out[new_key] = sanitize_bat_tu_public(v)
        return out
    return obj
