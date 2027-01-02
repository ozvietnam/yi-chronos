# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Bee 25 (ADR-0059 — Tổng Vận Đinh Mùi 2027 `engine/cross_paradigm/tong_van_2027.py`):
- Khử lặp khuôn văn (`maxJaccard4 < 0.30`) trên cả bộ 8 lá số (2 bộ chuẩn, 28 cặp/bộ)
  lẫn bộ rộng 16 lá số (`120` cặp, đủ 5 hành Nhật chủ, âm/dương, nam & nữ).
- Đạt `Jaccard4 < 0.30` cả trên cặp cực khó `N1` nam vs `N4` nữ cùng ngày giờ sinh.
- Tất định tuyệt đối (2 lần gọi trả đúng 1 chuỗi JSON), giữ nguyên schema & an toàn đồng hồ
  (2026, 2027 trước Lập Xuân, 2027 sau Lập Xuân, 2028 — không bom đồng hồ cứng 2027).
- Sạch 0 CJK, 0 `PUBLIC_DOMAIN`, 0 mã nội bộ (`SP_*`, `urn:yi:*`), 0 PII ngày/giờ/năm sinh,
  0 thuật ngữ Hán-Việt cấm ở mặt tiền.
"""
from __future__ import annotations

import itertools
import json
import re
import unicodedata

from engine.cross_paradigm.tong_van_2027 import (
    METHOD_ID,
    TARGET_YEAR,
    TET_DINH_MUI_2027_ISO,
    build_tong_van_dinh_mui_2027,
)

# Bộ 8 lá số chuẩn (khớp tập hồ sơ giả lập luồng yi-bat-tu, Zero-PII)
PROFILES_8_A: list[tuple[str, str]] = [
    ("1984-03-15T08:30", "nam"),
    ("1990-07-22T14:15", "nữ"),
    ("1995-10-18T06:45", "nam"),
    ("2001-01-10T21:20", "nữ"),
    ("1978-04-05T10:10", "nữ"),
    ("1988-06-12T16:40", "nam"),
    ("1992-11-03T04:50", "nữ"),
    ("2003-12-25T19:05", "nam"),
]

# Bộ 8 lá số đối chiếu thứ hai (từ tập hồi quy Ca 387, Zero-PII)
PROFILES_8_B: list[tuple[str, str]] = [
    ("1990-05-15T10:30", "nam"),
    ("1985-11-22T21:15", "nữ"),
    ("1978-02-04T03:45", "nam"),
    ("1995-08-19T14:20", "nữ"),
    ("1984-11-15T06:30:00", "nam"),
    ("1990-07-08T12:10:00", "nữ"),
    ("1979-07-12T14:20:00", "nữ"),
    ("1968-03-21T00:05:00", "nam"),
]

# Bộ rộng 16 lá số (120 cặp): đủ 5 hành Nhật chủ (Mộc/Hỏa/Thổ/Kim/Thủy), âm/dương, nam/nữ
PROFILES_16: list[tuple[str, str]] = PROFILES_8_A + [
    ("1975-09-09T02:15", "nam"),
    ("1982-02-14T23:10", "nữ"),
    ("1986-08-30T11:20", "nam"),
    ("1993-05-01T15:45", "nữ"),
    ("1997-12-08T07:50", "nam"),
    ("2000-04-03T14:00", "nữ"),
    ("1967-08-25T09:00", "nam"),
    ("2005-06-18T18:30", "nữ"),
]

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_INTERNAL_RE = re.compile(r"SP_[A-Z0-9_]+|urn:yi:|PUBLIC_DOMAIN", re.IGNORECASE)
_FORBIDDEN_TIER1_RE = re.compile(
    r"h[ỉỷ]\s*thần|k[ỵị]\s*thần|dụng\s*thần|nhật\s*chủ|đại\s*vận|"
    r"thể\s+và\s+dụng|hào\s*\d+\s*động|nội\s*lực\s*\d|%|"
    r"ngô\s+tất\s+tố|kinh\s+dịch\s+trọn\s+bộ|xuân\s+cang|nguyễn\s+hiến\s+lê|"
    r"bằng\s+bằng|còn\s+0\s+năm",
    re.IGNORECASE,
)


def _word_4grams(text: str, *, strip_punct: bool = True) -> set[tuple[str, ...]]:
    norm = unicodedata.normalize("NFC", text.lower())
    if strip_punct:
        norm = re.sub(r"[^\w\s]", " ", norm, flags=re.UNICODE)
    words = [w for w in norm.split() if w]
    return {tuple(words[i : i + 4]) for i in range(max(0, len(words) - 3))}


def _jaccard_4(a: str, b: str, *, strip_punct: bool = True) -> float:
    sa = _word_4grams(a, strip_punct=strip_punct)
    sb = _word_4grams(b, strip_punct=strip_punct)
    if not sa and not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def _max_avg_jaccard(texts: list[str], *, strip_punct: bool = True) -> tuple[float, float]:
    scores = [
        _jaccard_4(a, b, strip_punct=strip_punct)
        for a, b in itertools.combinations(texts, 2)
    ]
    return max(scores), sum(scores) / len(scores)


def _front_text(out: dict) -> str:
    bt = out["bat_tu"]
    hl = out["ha_lac"]
    st = hl.get("active_stage") or {}
    mh = out["mai_hoa_tet"]
    syn = out["synthesis"]
    return " ".join(
        p
        for p in (
            syn.get("plain_summary_vi") or "",
            bt.get("verdict_label_vi") or "",
            bt.get("thanh_troc_label_vi") or "",
            bt.get("combo_summary_vi") or "",
            bt.get("thap_than_plain_vi") or "",
            st.get("loi_hao_text") or "",
            mh.get("the_dung_summary_vi") or "",
            syn.get("framing_note_vi") or "",
        )
        if p
    )


def _card_visible(out: dict) -> str:
    st = out["ha_lac"].get("active_stage") or {}
    return " ".join(
        p
        for p in (
            out["synthesis"].get("plain_summary_vi") or "",
            out["bat_tu"].get("year_can_chi") or "",
            out["bat_tu"].get("verdict_label_vi") or "",
            st.get("quai_name_vi") or "",
            out["ha_lac"].get("tien_thien_quai") or "",
            out["ha_lac"].get("hau_thien_quai") or "",
            out["mai_hoa_tet"].get("chanh_quai") or "",
            out["mai_hoa_tet"].get("bien_quai") or "",
            out["mai_hoa_tet"].get("the_dung_summary_vi") or "",
            out["synthesis"].get("framing_note_vi") or "",
        )
        if p
    )


def test_bee25_8_profiles_jaccard4_under_030() -> None:
    for group_name, profiles in (("PROFILES_8_A", PROFILES_8_A), ("PROFILES_8_B", PROFILES_8_B)):
        outs = [build_tong_van_dinh_mui_2027(birth_datetime_local=dt, gender=g) for dt, g in profiles]
        assert len(outs) == 8
        for strip_punct in (True, False):
            for scope_name, fn in (
                ("plain_summary_vi", lambda o: o["synthesis"]["plain_summary_vi"]),
                ("card_visible", _card_visible),
                ("front_text", _front_text),
            ):
                mx, avg = _max_avg_jaccard([fn(o) for o in outs], strip_punct=strip_punct)
                assert mx < 0.30, (
                    f"{group_name} {scope_name} (strip={strip_punct}): "
                    f"maxJaccard4={mx:.4f} >= 0.30 (avg={avg:.4f})"
                )


def test_bee25_16_profiles_jaccard4_under_030() -> None:
    outs = [build_tong_van_dinh_mui_2027(birth_datetime_local=dt, gender=g) for dt, g in PROFILES_16]
    assert len(outs) == 16
    for strip_punct in (True, False):
        for scope_name, fn in (
            ("plain_summary_vi", lambda o: o["synthesis"]["plain_summary_vi"]),
            ("card_visible", _card_visible),
            ("front_text", _front_text),
        ):
            mx, avg = _max_avg_jaccard([fn(o) for o in outs], strip_punct=strip_punct)
            assert mx < 0.30, (
                f"PROFILES_16 {scope_name} (strip={strip_punct}): "
                f"maxJaccard4={mx:.4f} >= 0.30 (avg={avg:.4f})"
            )


def test_bee25_same_birth_diff_gender_under_030() -> None:
    n1 = build_tong_van_dinh_mui_2027(birth_datetime_local="1990-05-15T10:30", gender="nam")
    n4 = build_tong_van_dinh_mui_2027(birth_datetime_local="1990-05-15T10:30", gender="nữ")
    assert _jaccard_4(n1["synthesis"]["plain_summary_vi"], n4["synthesis"]["plain_summary_vi"]) < 0.30
    assert _jaccard_4(_front_text(n1), _front_text(n4)) < 0.30


def test_bee25_deterministic_exact_json() -> None:
    cases = [
        {"birth_datetime_local": "1984-03-15T08:30", "gender": "nam", "timezone": "Asia/Ho_Chi_Minh"},
        {"birth_datetime_local": "1970-06-15T07:15", "gender": "nam", "timezone": "Etc/GMT-8"},
        {"birth_datetime_local": "1992-11-03T04:50", "gender": "nữ", "target_year": 2028},
    ]
    for kw in cases:
        j1 = json.dumps(build_tong_van_dinh_mui_2027(**kw), ensure_ascii=False, sort_keys=True)
        j2 = json.dumps(build_tong_van_dinh_mui_2027(**kw), ensure_ascii=False, sort_keys=True)
        assert j1 == j2, kw


def test_bee25_schema_contract_and_clock_safety() -> None:
    expected_top = {
        "method_id",
        "target_year",
        "year_can_chi",
        "timezone",
        "bat_tu",
        "ha_lac",
        "mai_hoa_tet",
        "synthesis",
    }
    expected_bt = {
        "year_can_chi",
        "stem_element",
        "branch_element",
        "thap_than_vs_dm",
        "thap_than_plain_vi",
        "verdict",
        "verdict_label_vi",
        "matches_dung_than",
        "matches_hy_than",
        "matches_ky_than",
        "current_dai_van",
        "thanh_troc_label_vi",
        "combo_summary_vi",
        "phe_minh_pct",
    }

    o26 = build_tong_van_dinh_mui_2027(birth_datetime_local="1984-03-15T08:30", gender="nam", target_year=2026)
    o27_pre = build_tong_van_dinh_mui_2027(
        birth_datetime_local="1984-03-15T08:30",
        gender="nam",
        target_year=2027,
        tet_moment_iso="2027-02-01T12:00:00",
    )
    o27_post = build_tong_van_dinh_mui_2027(
        birth_datetime_local="1984-03-15T08:30",
        gender="nam",
        target_year=2027,
        tet_moment_iso=TET_DINH_MUI_2027_ISO,
    )
    o28 = build_tong_van_dinh_mui_2027(birth_datetime_local="1984-03-15T08:30", gender="nam", target_year=2028)

    for out, yr, cc in (
        (o26, 2026, "Bính Ngọ"),
        (o27_pre, 2027, "Đinh Mùi"),
        (o27_post, 2027, "Đinh Mùi"),
        (o28, 2028, "Mậu Thân"),
    ):
        assert set(out.keys()) == expected_top
        assert out["method_id"] == METHOD_ID
        assert out["target_year"] == yr
        assert out["year_can_chi"] == cc
        assert set(out["bat_tu"].keys()) == expected_bt
        assert out["synthesis"]["schools_linked"] == ["bat_tu", "ha_lac", "mai_hoa"]

    assert TARGET_YEAR == 2027
    # Không bom đồng hồ cứng 2027 / Đinh Mùi ở các năm khác
    assert "2027" not in o26["synthesis"]["plain_summary_vi"]
    assert "Đinh Mùi" not in o26["synthesis"]["plain_summary_vi"]
    assert "2027" not in o26["synthesis"]["framing_note_vi"]
    assert "2027" not in o28["synthesis"]["plain_summary_vi"]
    assert "Đinh Mùi" not in o28["synthesis"]["plain_summary_vi"]
    assert "2027" not in o28["synthesis"]["framing_note_vi"]

    # Ranh giới trước/sau giao thừa 2027 không ghi nhầm ngày âm 25/12/2026 thành "Nền Tết 2027"
    assert o27_pre["mai_hoa_tet"]["lunar_date"] == "25/12/2026"
    assert "trước giao thừa 2027" in o27_pre["synthesis"]["plain_summary_vi"]
    assert "Nền Tết 2027" not in o27_pre["synthesis"]["plain_summary_vi"]
    assert o27_post["mai_hoa_tet"]["lunar_date"] == "01/01/2027"
    assert "Nền Tết 2027 Quải → Đại Tráng" in o27_post["synthesis"]["plain_summary_vi"]


def test_bee25_zero_cjk_internal_pii_and_natural_last_year() -> None:
    for dt, g in PROFILES_16:
        out = build_tong_van_dinh_mui_2027(birth_datetime_local=dt, gender=g)
        dump = json.dumps(out, ensure_ascii=False)
        ft = unicodedata.normalize("NFC", _front_text(out))

        assert not _CJK_RE.search(dump), (dt, "CJK leaked")
        assert not _INTERNAL_RE.search(dump), (dt, "internal/PUBLIC_DOMAIN token leaked")
        assert not _FORBIDDEN_TIER1_RE.search(ft), (dt, _FORBIDDEN_TIER1_RE.search(ft).group(0), ft)
        assert not re.search(
            r"\b(thể|dụng|sinh|khắc)\b",
            out["mai_hoa_tet"].get("the_dung_summary_vi") or "",
            re.IGNORECASE,
        ), (dt, out["mai_hoa_tet"].get("the_dung_summary_vi"))

        yyyy, mmdd, hhmm = dt[:4], dt[5:10], dt[11:16]
        for tok in (yyyy, mmdd, hhmm):
            assert tok not in dump, (dt, tok)

    o97 = build_tong_van_dinh_mui_2027(birth_datetime_local="1997-12-08T07:50", gender="nam")
    assert "năm cuối chặng Kỷ Dậu" in o97["synthesis"]["plain_summary_vi"]
    assert "còn 0 năm" not in o97["synthesis"]["plain_summary_vi"]
