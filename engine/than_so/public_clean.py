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


def format_relationship_type_vi(rel: str | None) -> str:
    key = str(rel or "").strip().lower()
    return RELATIONSHIP_TYPE_VI.get(key, key or "đối tác")


_EXACT_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    (
        "Method facts — không publish nguyên văn Campbell trước 2027.",
        "Tóm lược phương pháp đếm tần suất chữ-số cổ điển.",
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
    ("Decoz Method A", "cách tính chuẩn A"),
    ("Decoz (cách A)", "Cách chuẩn A"),
    ("Decoz cách A", "cách tính chuẩn A"),
    ("Decoz cách B", "cách B"),
    ("Decoz A:", "Cách chuẩn A:"),
    ("Decoz từng phần", "Cộng từng phần"),
    ("Decoz per-part", "cộng từng phần"),
    ("Decoz Birthday Number (từ number_meanings) — khung khác Cheiro.", "Góc nhìn Ngày Sinh Pythagoras — khung tham chiếu song song với Cheiro."),
    ("Chuẩn YI = Decoz cách A", "Cách tính chuẩn A"),
    ("Chuẩn YI = Decoz:", "Cách tính chuẩn:"),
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
    ("Cùng series 1–4 (Sun–Uranus)", "Cùng cặp số 1–4 (Mặt Trời – Thiên Vương)"),
    ("Cùng series 2–7 (Moon–Neptune)", "Cùng cặp số 2–7 (Mặt Trăng – Hải Vương)"),
    ("1–4 (Sun–Uranus)", "1–4 (Mặt Trời – Thiên Vương)"),
    ("2–7 (Moon–Neptune)", "2–7 (Mặt Trăng – Hải Vương)"),
    ("cảm thông series", "cảm thông cùng cặp"),
    ("(four_eight_care)", "(cân bằng cặp 4–8)"),
    ("four_eight_care", "cân bằng cặp 4–8"),
    ("tích chập chính xác toàn bộ 9^8 = ", "tính đầy đủ trên toàn bộ "),
    ("YI-CHRONOS · ", ""),
    ("YI-CHRONOS", "Hệ Thần Số Pythagoras"),
    ("worldnumerology.com", "truyền thống Pythagoras"),
    ("lynsreadings", "tham khảo cổ điển"),
    ("affinitynumerology", "tham khảo cổ điển"),
    ("Florence Campbell", "tài liệu cổ điển"),
    ("Hans Decoz", "hệ Pythagoras cổ điển"),
    ("Campbell", "tài liệu cổ điển"),
    ("Decoz", "Pythagoras cổ điển"),
    ("Jordan/Goodwin", "tài liệu cận đại"),
)

_CLEAN_RES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bschema\s+v\d+\b", re.IGNORECASE), "bản chuẩn"),
    (re.compile(r"\bMethod\s+A\b", re.IGNORECASE), "cách tính chuẩn A"),
    (re.compile(r"\bSeries\s+(?=\d[–-]\d)"), "Cặp số "),
    (re.compile(r"\bseries\s+(?=\d[–-]\d)"), "cặp số "),
    (re.compile(r"\bExpression\b"), "Sứ Mệnh"),
    (re.compile(r"\(\s*\)"), ""),
    (re.compile(r"[ \t]{2,}"), " "),
)


def sanitize_than_so_text(text: str) -> str:
    """Loại bỏ tên tác giả còn bản quyền và nhãn nội bộ khỏi văn bản công khai."""
    s = text
    for old, new in _EXACT_REPLACEMENTS:
        if old in s:
            s = s.replace(old, new)
    # Quét không phân biệt hoa/thường cho phần còn sót
    if re.search(r"campbell|decoz|yi-chronos|worldnumerology|lynsreadings|affinitynumerology|moon[–-]neptune|sun[–-]uranus", s, re.IGNORECASE):
        s = re.sub(r"\b(?:florence\s+)?campbell\b", "tài liệu cổ điển", s, flags=re.IGNORECASE)
        s = re.sub(r"\b(?:hans\s+)?decoz\b", "Pythagoras cổ điển", s, flags=re.IGNORECASE)
        s = re.sub(r"\byi-chronos\b", "Hệ Thần Số Pythagoras", s, flags=re.IGNORECASE)
        s = re.sub(r"\b(?:worldnumerology\.com|lynsreadings|affinitynumerology)\b", "tham khảo cổ điển", s, flags=re.IGNORECASE)
        s = re.sub(r"moon[–-]neptune", "Mặt Trăng – Hải Vương", s, flags=re.IGNORECASE)
        s = re.sub(r"sun[–-]uranus", "Mặt Trời – Thiên Vương", s, flags=re.IGNORECASE)
    for rx, repl in _CLEAN_RES:
        s = rx.sub(repl, s)
    return s.strip()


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
