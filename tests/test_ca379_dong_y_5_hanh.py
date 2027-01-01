"""Kiểm thử hồi quy bổ sung Ca 379 (sau #1970):
1. Mốc Can Chi ngày trong `weekly_planner._compute_day_pillar` phải khớp
   100% với `engine.bat_tu.extract_tu_tru` trên 70 ngày liên tiếp (bao gồm
   đầu năm 2026 và dịp Tết Đinh Mùi 2027-02-06 = Bính Thìn).
2. Khi dùng mốc `Ất Hợi` đã sửa, `weekly_plan` và `monthly_health` đủ 5/5 hành
   vẫn giữ 4-gram Jaccard < 0.45 ở cả lớp Markdown và JSON.
"""
from __future__ import annotations

import itertools
import json
import re
from datetime import date, timedelta

from engine.bat_tu import extract_tu_tru
from engine.dong_y.health_monthly_view import (
    build_monthly_health_view,
    render_monthly_view_markdown,
)
from engine.dong_y.weekly_planner import (
    _compute_day_pillar,
    build_weekly_plan,
    render_weekly_markdown,
)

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


def test_day_pillar_anchor_matches_extract_tu_tru_70_days() -> None:
    assert _compute_day_pillar(2026, 1, 1) == ("Ất", "Hợi")
    assert _compute_day_pillar(2027, 2, 6) == ("Bính", "Thìn")
    mismatches = []
    # 35 ngày đầu 2026 + 35 ngày quanh Tết Đinh Mùi 2027
    for base_d in (date(2026, 1, 1), date(2027, 1, 20)):
        for offset in range(35):
            d = base_d + timedelta(days=offset)
            got = _compute_day_pillar(d.year, d.month, d.day)
            day = extract_tu_tru(f"{d.isoformat()}T12:00", "Asia/Ho_Chi_Minh")["pillars"]["day"]
            exp = (day["stem"], day["branch"])
            if got != exp:
                mismatches.append((d.isoformat(), got, exp))
    assert not mismatches, mismatches


def test_monthly_and_weekly_json_and_md_distinct_across_5_elements() -> None:
    m_md, m_json, w_md, w_json = {}, {}, {}, {}
    for dt, expected_el in FIVE_ELEMENT_DATES:
        base = extract_tu_tru(dt, "Asia/Ho_Chi_Minh")
        mv = build_monthly_health_view({"pillars": base["pillars"]}, current_year=2027)
        md_m = render_monthly_view_markdown(mv)
        assert "Tổng quát" not in md_m
        m_md[expected_el] = md_m
        m_json[expected_el] = json.dumps(mv, ensure_ascii=False)

        wp = build_weekly_plan(dt, "Asia/Ho_Chi_Minh", start_date="2027-02-06")
        assert wp.days[0]["can_chi"] == "Bính Thìn"
        w_md[expected_el] = render_weekly_markdown(wp)
        w_json[expected_el] = json.dumps(wp.to_dict(), ensure_ascii=False)

    for label, bucket in (
        ("monthly_md", m_md),
        ("monthly_json", m_json),
        ("weekly_md", w_md),
        ("weekly_json", w_json),
    ):
        scores = [
            (a, b, _jaccard(bucket[a], bucket[b]))
            for a, b in itertools.combinations(bucket.keys(), 2)
        ]
        assert all(s < 0.45 for _, _, s in scores), (label, scores)
