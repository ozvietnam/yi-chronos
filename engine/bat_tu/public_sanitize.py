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
            r"Thiệu\s+Vĩ\s+Hoa\s*&\s*Trần\s+Viên\s*[—–-]\s*(?:«)?Dự\s+đoán\s+(?:theo\s+)?Tứ\s+trụ(?:»)?\s*"
            r"\(NXB\s+Văn\s+h[oó][aà]\s+Thông\s+tin,\s*dịch\s+giả\s+Nguyễn\s+Văn\s+Mậu[^)]{0,40}\)",
            re.IGNORECASE,
        ),
        "Hệ quy chiếu Tứ Trụ cổ truyền",
    ),
    (re.compile(r"Thiệu\s+Vĩ\s+Hoa\s*&\s*Trần\s+Viên", re.IGNORECASE), "hệ quy chiếu Tứ Trụ"),
    (re.compile(r"NXB\s+Văn\s+h[oó][aà]\s+Thông\s+tin", re.IGNORECASE), "tư liệu cổ truyền"),
    (re.compile(r"(?:dịch\s+giả\s+)?Nguyễn\s+Văn\s+Mậu(?:\s+dịch)?", re.IGNORECASE), "bản dịch cổ truyền"),
    (re.compile(r",?\s*tái\s+bản\s+lần\s+(?:thứ\s+)?\d{1,2}", re.IGNORECASE), ""),
    (re.compile(r"Thiệu\s+Vĩ\s+Hoa,?\s*«Dự\s+đoán\s+(?:theo\s+)?Tứ\s+trụ»", re.IGNORECASE), "hệ quy chiếu Tứ Trụ"),
    (re.compile(r"Thiệu\s+Vĩ\s+Hoa,?\s*«Chu\s+Dịch\s+dự\s+đoán\s+học»", re.IGNORECASE), "hệ quy chiếu Chu Dịch"),
    (re.compile(r"Thiệu\s+Vĩ\s+Hoa", re.IGNORECASE), "hệ quy chiếu Tứ Trụ"),
    (re.compile(r"Trần\s+Viên", re.IGNORECASE), "hệ quy chiếu Tứ Trụ"),
    (re.compile(r"«?Dự\s+đoán\s+(?:theo\s+)?Tứ\s+trụ»?", re.IGNORECASE), "hệ quy chiếu Tứ Trụ"),
    (re.compile(r"«?Dự\s+báo\s+theo\s+Tử\s+Bình»?", re.IGNORECASE), "hệ quy chiếu Tử Bình"),
    (re.compile(r"«?Chu\s+Dịch\s+dự\s+đoán\s+học»?", re.IGNORECASE), "hệ quy chiếu Chu Dịch"),
    (re.compile(r"Học\s+Năng,?\s*«Bát\s+Tự\s+Hà\s+Lạc\s+Lược\s+Khảo»(?:\s*\(Sài\s+Gòn,?\s*1974\))?", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"«?Bát\s+Tự\s+Hà\s+Lạc\s+Lược\s+Khảo»?", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"\(Sài\s+Gòn,?\s*1974\)", re.IGNORECASE), ""),
    (re.compile(r"Học\s+Năng", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"Nguyễn\s+Hiến\s+Lê", re.IGNORECASE), "tư liệu tham khảo hiện đại"),
    (re.compile(r"\bNHL\b"), "hệ tham chiếu"),
    (re.compile(r"Xuân\s+Cang,?\s*«Tám\s+chữ\s+Hà\s+Lạc(?:\s+và\s+quỹ\s+đạo\s+đời\s+người)?»", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"Xuân\s+Cang\s*[—–-]?\s*«?Bát\s+Tự\s+Hà\s+Lạc\s+(?:và|&)\s+Quỹ\s+Đạo\s+Đời\s+Người»?", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"Xuân\s+Cang\s*[—–-]\s*Tám\s+chữ\s+Hà\s+Lạc\s+và\s+quỹ\s+đạo\s+đời\s+người", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"«?Tám\s+chữ\s+Hà\s+Lạc(?:\s+và\s+quỹ\s+đạo\s+đời\s+người)?»?", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"«?Bát\s+Tự\s+Hà\s+Lạc\s+(?:và|&)\s+Quỹ\s+Đạo\s+Đời\s+Người»?", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"Xuân\s+Cang", re.IGNORECASE), "hệ quy chiếu Hà Lạc cổ truyền"),
    (re.compile(r"Hoàng\s+Tuấn\s*[—–-]\s*Lý\s+Thuyết\s+Tượng\s+Số", re.IGNORECASE), "hệ quy chiếu Tượng Số"),
    (re.compile(r"Lý\s+Thuyết\s+Tượng\s+Số", re.IGNORECASE), "hệ quy chiếu Tượng Số"),
    (re.compile(r"Hoàng\s+Tuấn", re.IGNORECASE), "hệ quy chiếu Tượng Số"),
    (re.compile(r",?\s*kèm\s+số\s+trang", re.IGNORECASE), ""),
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
    s = s.replace("xem).", "xem cổ thư).")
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
