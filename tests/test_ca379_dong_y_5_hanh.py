# -*- coding: utf-8 -*-
"""Hồi quy Ca 379: [379-DY-MONTHLY-01] & [379-DY-WEEKLY-01] — đủ 5 hành, 0 'Mood:', Jaccard < 0.45."""

from __future__ import annotations

import json

from engine.bat_tu import extract_tu_tru
from engine.dong_y.health_monthly_view import build_monthly_health_view, render_monthly_view_markdown
from engine.dong_y.weekly_planner import build_weekly_plan, render_weekly_markdown

# 5 ngày sinh liên tiếp thuộc đủ 5 hành bản mệnh (Can ngày: Giáp=Mộc, Bính=Hỏa, Mậu=Thổ, Canh=Kim, Nhâm=Thủy)
_FIVE_DATES = (
    "1990-07-02T09:00:00",  # xác minh trực tiếp element từ output
    "1990-07-04T09:00:00",
    "1990-07-06T09:00:00",
    "1990-07-08T09:00:00",
    "1990-07-10T09:00:00",
)


def _jaccard_4gram(a: str, b: str) -> float:
    ta, tb = a.lower().split(), b.lower().split()
    ga = {tuple(ta[i : i + 4]) for i in range(max(0, len(ta) - 3))}
    gb = {tuple(tb[i : i + 4]) for i in range(max(0, len(tb) - 3))}
    return len(ga & gb) / len(ga | gb) if (ga or gb) else 0.0


def test_monthly_health_all_5_elements_distinct_and_clean() -> None:
    seen: dict[str, dict] = {}
    for bdt in _FIVE_DATES:
        base = extract_tu_tru(bdt, "Asia/Ho_Chi_Minh")
        mv = build_monthly_health_view({"pillars": base["pillars"]}, current_year=2027)
        el = mv["day_master_element"]
        assert len(mv["summary"]["loi_khuyen_chien_luoc"]) >= 4, (el, mv["summary"])
        md = render_monthly_view_markdown(mv)
        raw = json.dumps(mv, ensure_ascii=False) + "\n" + md
        for bad in ("Tổng quát", "Thái quá ngũ tạng nào", "KHÍ NGŨ TẠNG", "Quan Sát — ÁP LỰC", "Nhật chủ"):
            assert bad not in raw, (el, bad)
        seen[el] = mv
    assert set(seen.keys()) == {"mộc", "hỏa", "thổ", "kim", "thủy"}

    els = sorted(seen.keys())
    for i in range(len(els)):
        for j in range(i + 1, len(els)):
            a = " ".join(seen[els[i]]["summary"]["loi_khuyen_chien_luoc"])
            b = " ".join(seen[els[j]]["summary"]["loi_khuyen_chien_luoc"])
            score = _jaccard_4gram(a, b)
            assert score < 0.45, f"monthly strategy ({els[i]}, {els[j]}) Jaccard={score:.4f}"


def test_weekly_plan_all_5_elements_distinct_and_no_mood_en() -> None:
    seen: dict[str, str] = {}
    for bdt in _FIVE_DATES:
        wk = build_weekly_plan(bdt, "Asia/Ho_Chi_Minh", start_date="2027-02-06")
        md = render_weekly_markdown(wk)
        assert "Mood:" not in md
        assert "Nhật chủ:" not in md
        assert "Mộc khắc" not in md or wk.day_master_element in ("mộc", "thổ")
        assert "KIM khắc Mộc" not in md
        assert "Nhịp cảm xúc:" in md
        text = " ".join(
            f"{d['relation_to_dm']} {d['mood']} {d['bai_niem_sang']} {d['bai_niem_toi']} {' '.join(d['thuc_an_dac_biet'])} {d['van_dong']} {d['reminder']}"
            for d in wk.days
        )
        seen[wk.day_master_element] = text
    assert set(seen.keys()) == {"mộc", "hỏa", "thổ", "kim", "thủy"}

    els = sorted(seen.keys())
    for i in range(len(els)):
        for j in range(i + 1, len(els)):
            score = _jaccard_4gram(seen[els[i]], seen[els[j]])
            assert score < 0.45, f"weekly ({els[i]}, {els[j]}) Jaccard={score:.4f}"
