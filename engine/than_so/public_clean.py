"""Làm sạch chuỗi hiển thị công khai cho Thần Số Học (JSON, HTML, PDF).

Chỉ lọc ở biên hiển thị/HTTP; không đổi khóa từ điển của tầng engine để giữ
nguyên hợp đồng kiểm thử nội bộ và các thành phần giao diện.
"""
from __future__ import annotations

import re
from typing import Any

RELATIONSHIP_TYPE_VI: dict[str, str] = {
    "spouse": "vợ chồng",
    "partner": "đối tác",
    "family": "gia đình",
    "colleague": "đồng nghiệp",
    "friend": "bạn bè",
}

_EXACT_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    (
        "Method facts — không publish nguyên văn Campbell trước 2027.",
        "Tóm lược phương pháp đếm tần suất chữ-số cổ điển.",
    ),
    (
        "KHÔNG publish PDF nguyên văn cho tới 2027.",
        "Chỉ dùng để tham khảo tóm lược học thuật.",
    ),
    (
        "Nguồn: Hans Decoz / worldnumerology.com, lynsreadings, affinitynumerology.",
        "Nguồn: truyền thống Thần số học Pythagoras cổ điển.",
    ),
    (
        "Hans Decoz & Tom Monte, 'Numerology: Key To Your Inner Self' (worldnumerology.com)",
        "Truyền thống Thần số học Pythagoras cổ điển",
    ),
    ("Balliett/Campbell/Cheiro/Decoz", "Balliett/Cheiro/Pythagoras cổ điển"),
    ("Balliett, Campbell, Cheiro, Decoz", "Balliett, Cheiro, Pythagoras cổ điển"),
    ("campbell-your-days-are-numbered", "bang-bao-ham-co-dien"),
    ("pythagorean_compatibility_decoz_style", "pythagorean_tuong_hop"),
    ("cheiro_decoz_dual_lens", "cheiro_pythagoras_dual_lens"),
    ("decoz_life_path", "duong_doi_pythagoras"),
    ("overwriting Decoz number_meanings archetypes", "ghi đè ý nghĩa chuẩn của các con số"),
    ("Jordan/Decoz hệ thống hóa sau — thư viện chưa có Jordan/Goodwin.", "Hệ Pythagoras hiện đại hệ thống hóa sau này."),
    ("Bảng Bao Hàm (Campbell)", "Bảng Bao Hàm cổ điển"),
    ("(Campbell Inclusion — số trội)", "(Bảng Bao Hàm — số trội)"),
    ("(Campbell Inclusion)", "(Bảng Bao Hàm cổ điển)"),
    (" (Campbell)", ""),
    ("Kiểm chứng Expression", "Kiểm chứng Sứ Mệnh"),
    ("Minor Expression", "Sứ Mệnh phụ"),
    ("Minor Sứ Mệnh", "Sứ Mệnh phụ"),
    ("Minor Soul Urge", "Khát Tâm phụ"),
    ("Minor Personality", "Nhân Cách phụ"),
    ("Chuẩn YI = Decoz cách A", "Cách tính chuẩn A"),
    ("Chuẩn YI = Decoz:", "Cách tính chuẩn:"),
    ("Chuẩn YI", "Cách tính chuẩn"),
    ("Decoz Method A", "cách tính chuẩn A"),
    ("Decoz (cách A)", "Cách chuẩn A"),
    ("Decoz cách A", "cách tính chuẩn A"),
    ("Decoz cách B", "cách B"),
    ("Decoz A:", "Cách chuẩn A:"),
    ("Decoz từng phần", "Cộng từng phần"),
    ("Decoz per-part", "cộng từng phần"),
    ("Decoz Birthday Number (từ number_meanings) — khung khác Cheiro.", "Góc nhìn Ngày Sinh Pythagoras — khung tham chiếu song song với Cheiro."),
    ("theo chuẩn Decoz", "theo chuẩn Pythagoras cổ điển"),
    ("chuẩn Decoz", "chuẩn Pythagoras cổ điển"),
    ("kiểu Decoz", "theo truyền thống Pythagoras"),
    ("theo Decoz", "theo cách cộng chuẩn"),
    ("từ Decoz", "từ truyền thống Pythagoras"),
    ("medium Decoz", "mức trung bình hệ Pythagoras"),
    ("Decoz low", "mức thấp hệ Pythagoras"),
    ("Decoz high", "mức cao hệ Pythagoras"),
    (" (Decoz)", ""),
    ("(Decoz:", "(Pythagoras:"),
    ("Cùng main line 3–6–9.", "Cùng trục chính 3–6–9."),
    ("Cùng series 1–4 (Sun–Uranus)", "Cùng cặp số 1–4 (Mặt Trời – Thiên Vương)"),
    ("Cùng series 2–7 (Moon–Neptune)", "Cùng cặp số 2–7 (Mặt Trăng – Hải Vương)"),
    ("1–4 (Sun–Uranus)", "1–4 (Mặt Trời – Thiên Vương)"),
    ("2–7 (Moon–Neptune)", "2–7 (Mặt Trăng – Hải Vương)"),
    ("cảm thông series", "cảm thông cùng cặp"),
    ("4↔8 linked:", "4↔8 gắn kết:"),
    ("(four_eight_care)", "(cân bằng cặp 4–8)"),
    ("four_eight_care", "cân bằng cặp 4–8"),
    ("Duality (Essence × Personal Year)", "Song hành (Nhịp năm × Năm cá nhân)"),
    ("Nguyên âm đầu (First Vowel)", "Nguyên âm đầu"),
    ("Timeline Transit/Essence 9 tuổi tới", "Hành trình chữ cái 9 tuổi tới"),
    ("merging Cheiro birth colors without conflict note", "gộp màu sắc mà không đối chiếu song song"),
    ("Partial: Cheiro 4 = electric blues/greys", "Một phần: số 4 theo Cheiro gắn sắc xanh dương sáng/xám"),
    ("https://archive.org/details/cheirosbookofnumbers (full PDF)", "Tư liệu cổ điển Cheiro (1926)"),
    ("YI-CHRONOS · ", ""),
    ("YI-CHRONOS", "Hệ Thần Số Pythagoras"),
)

_DOMAIN_RE = re.compile(
    r"\b(?:worldnumerology|lynsreadings|affinitynumerology|tracuuthansohoc)(?:\.com)?\b",
    re.IGNORECASE,
)

_CLEAN_RES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"(?:florence\s+)?campbell", re.IGNORECASE), "tài liệu cổ điển"),
    (re.compile(r"(?:hans\s+)?decoz", re.IGNORECASE), "Pythagoras cổ điển"),
    (re.compile(r"yi-chronos", re.IGNORECASE), "Hệ Thần Số Pythagoras"),
    (_DOMAIN_RE, "tham khảo cổ điển"),
    (re.compile(r"\b(?:jordan|goodwin)\b", re.IGNORECASE), "tác giả cận đại"),
    (re.compile(r"moon[–-]neptune", re.IGNORECASE), "Mặt Trăng – Hải Vương"),
    (re.compile(r"sun[–-]uranus", re.IGNORECASE), "Mặt Trời – Thiên Vương"),
    (re.compile(r"\bschema\s+v\d+\b", re.IGNORECASE), "bản chuẩn"),
    (re.compile(r"\bMethod\s+A\b", re.IGNORECASE), "cách tính chuẩn A"),
    (re.compile(r"\bmain\s+line\b", re.IGNORECASE), "trục chính"),
    (re.compile(r"\bSeries\s+(?=\d[–-]\d)"), "Cặp số "),
    (re.compile(r"\bseries\s+(?=\d[–-]\d)"), "cặp số "),
    (re.compile(r"\bCornerstone\b"), "Chữ đầu"),
    (re.compile(r"\bCapstone\b"), "Chữ cuối"),
    (re.compile(r"\bFirst\s+Vowel\b"), "Nguyên âm đầu"),
    (re.compile(r"\bEssence\b"), "Nhịp năm"),
    (re.compile(r"\bDuality\b"), "Song hành"),
    (re.compile(r"\bTransit\b"), "Hành trình chữ"),
    (re.compile(r"\bExpression\b"), "Sứ Mệnh"),
    (
        re.compile(
            r"(?:trên\s+)?(?:tích chập chính xác|tính đầy đủ trên)\s+toàn bộ\s+"
            r"(?:"
            r"9\^8(?:\s*=\s*43\.046\.721)?(?:\s+tổ hợp đều(?!\s+đặn))?"
            r"|43\.046\.721(?:\s+tổ hợp đều(?!\s+đặn))?"
            r"|tổ hợp đều(?!\s+đặn)"
            r")(?!\w)",
            re.IGNORECASE,
        ),
        "trên toàn bộ phân bố lý thuyết",
    ),
    (re.compile(r"\bmissing_ocr\b"), "chưa rõ bản quét"),
    (re.compile(r"\(\s*\)"), ""),
    (re.compile(r"[ \t]{2,}"), " "),
)
_LINE_REF_RE = re.compile(r"(?<![ \t])[ \t]*+\(~L\d+\)")


def sanitize_than_so_text(text: str) -> str:
    """Loại bỏ tên tác giả còn bản quyền và nhãn nội bộ khỏi văn bản công khai."""
    s = text
    for old, new in _EXACT_REPLACEMENTS:
        if old in s:
            s = s.replace(old, new)
    if "(~L" in s:
        s = _LINE_REF_RE.sub("", s)
    for rx, repl in _CLEAN_RES:
        s = rx.sub(repl, s)
    return s.strip()


def format_relationship_type_vi(rel: str | None) -> str:
    key = str(rel or "").strip().lower()
    if key in RELATIONSHIP_TYPE_VI:
        return RELATIONSHIP_TYPE_VI[key]
    return sanitize_than_so_text(key) or "đối tác"


def sanitize_than_so_obj(obj: Any) -> Any:
    """Trả bản sao đã làm sạch toàn bộ giá trị chuỗi, giữ nguyên tên khóa dict."""
    if isinstance(obj, str):
        return sanitize_than_so_text(obj)
    if isinstance(obj, list):
        return [sanitize_than_so_obj(v) for v in obj]
    if isinstance(obj, dict):
        return {
            k: (
                format_relationship_type_vi(v)
                if k == "relationship_type" and isinstance(v, str)
                else sanitize_than_so_obj(v)
            )
            for k, v in obj.items()
        }
    return obj
