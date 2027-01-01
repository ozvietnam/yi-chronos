"""Kiểm thử hồi quy Ca 379 (`379-DY-MONTHLY-01` & `379-DY-WEEKLY-01`):
- Đủ 5/5 hành Đông y 12 tháng đều có `loi_khuyen_chien_luoc` (không rỗng, 0 'Tổng quát', 0 '650.30.820', 0 'Nhật chủ', 0 'Quan Sát').
- `weekly-plan` 10/10 cặp khác hành có 4-gram Jaccard < 0.45 và 0 nhãn tiếng Anh 'Mood:'.
- Hai người cùng hành ngày khác mùa sinh vẫn có điểm riêng trong chiến lược cả năm.
"""
from __future__ import annotations

import itertools
import json
import re

from engine.bat_tu import extract_tu_tru
from engine.dong_y.health_monthly_view import (
    build_monthly_health_view,
    render_monthly_view_markdown,
)
from engine.dong_y.weekly_planner import build_weekly_plan, render_weekly_markdown

FIVE_ELEMENT_DATES = (
    ("1990-07-08T10:30", "mộc"),
    ("1990-07-01T10:30", "hỏa"),
    ("1990-07-02T10:30", "thổ"),
    ("1990-07-04T10:30", "kim"),
    ("1990-07-06T10:30", "thủy"),
)


def _ngrams4(text: str) -> set[tuple[str, ...]]:
    toks = re.findall(r"\w+", text.lower())
    return {tuple(toks[i : i + 4]) for i in range(max(0, len(toks) - 3))}


def _jaccard(a: str, b: str) -> float:
    sa, sb = _ngrams4(a), _ngrams4(b)
    if not sa and not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def test_monthly_health_all_5_elements_complete_and_clean() -> None:
    md_by_el: dict[str, str] = {}
    for dt, expected_el in FIVE_ELEMENT_DATES:
        base = extract_tu_tru(dt, "Asia/Ho_Chi_Minh")
        mv = build_monthly_health_view({"pillars": base["pillars"]}, current_year=2027)
        assert mv["day_master_element"] == expected_el
        assert len(mv["months"]) == 12
        strat = mv["summary"]["loi_khuyen_chien_luoc"]
        assert len(strat) >= 4, (expected_el, strat)
        raw = json.dumps(mv, ensure_ascii=False)
        md = render_monthly_view_markdown(mv)
        md_by_el[expected_el] = md
        for m in mv["months"]:
            assert m["tang_dac_biet"] != "Tổng quát"
        for bad in ("Tổng quát", "650.30.820", "Thái quá ngũ tạng nào", "Nhật chủ", "Quan Sát", "cổ vai gáy"):
            assert bad not in raw, (expected_el, bad)
        for bad in ("650.30.820", "Thái quá ngũ tạng nào", "Nhật chủ", "Quan Sát", "cổ vai gáy"):
            assert bad not in md, (expected_el, bad)

    # Hai ngày cùng hành Mộc nhưng khác mùa sinh (1990-07-08 vs 1995-02-02) không đồng nhất 100%
    b1 = extract_tu_tru("1990-07-08T10:30", "Asia/Ho_Chi_Minh")
    b2 = extract_tu_tru("1995-02-02T10:30", "Asia/Ho_Chi_Minh")
    m1 = build_monthly_health_view({"pillars": b1["pillars"]}, current_year=2027)
    m2 = build_monthly_health_view({"pillars": b2["pillars"]}, current_year=2027)
    assert m1["summary"] != m2["summary"]

    # 10/10 cặp khác hành có 4-gram Jaccard < 0.45
    scores = [
        (a, b, _jaccard(md_by_el[a], md_by_el[b]))
        for a, b in itertools.combinations(md_by_el.keys(), 2)
    ]
    assert all(s < 0.45 for _, _, s in scores), scores


def test_weekly_plan_all_5_elements_low_jaccard_and_no_english_mood() -> None:
    md_by_el: dict[str, str] = {}
    for dt, expected_el in FIVE_ELEMENT_DATES:
        wp = build_weekly_plan(dt, "Asia/Ho_Chi_Minh", start_date="2027-02-06")
        assert wp.day_master_element == expected_el
        assert len(wp.days) == 7
        md = render_weekly_markdown(wp)
        md_by_el[expected_el] = md
        raw = json.dumps(wp.to_dict(), ensure_ascii=False)
        for bad in ("Mood:", "Nhật chủ", "Tài (Mộc khắc)", "KIM khắc Mộc", "650.30.820", "cổ vai gáy"):
            assert bad not in raw, (expected_el, bad)
            assert bad not in md, (expected_el, bad)
        assert "Nhịp tinh thần:" in md

    scores = [
        (a, b, _jaccard(md_by_el[a], md_by_el[b]))
        for a, b in itertools.combinations(md_by_el.keys(), 2)
    ]
    assert all(s < 0.45 for _, _, s in scores), scores
