# -*- coding: utf-8 -*-
"""Hồi quy Ca 379 V2: [379-DY-MONTHLY-01], [379-DY-WEEKLY-01], mốc Can Chi ngày khớp extract_tu_tru."""

from __future__ import annotations

import json

from engine.bat_tu import extract_tu_tru
from engine.dong_y.health_monthly_view import build_monthly_health_view, render_monthly_view_markdown
from engine.dong_y.weekly_planner import _compute_day_pillar, build_weekly_plan, render_weekly_markdown

# 5 ngày sinh thuộc đủ 5 hành bản mệnh (Hỏa, Thổ, Kim, Thủy, Mộc)
_FIVE_DATES = (
    "1990-07-01T09:00:00",
    "1990-07-02T09:00:00",
    "1990-07-04T09:00:00",
    "1990-07-06T09:00:00",
    "1990-07-08T09:00:00",
)


def _jaccard_4gram(a: str, b: str) -> float:
    ta, tb = a.lower().split(), b.lower().split()
    ga = {tuple(ta[i : i + 4]) for i in range(max(0, len(ta) - 3))}
    gb = {tuple(tb[i : i + 4]) for i in range(max(0, len(tb) - 3))}
    return len(ga & gb) / len(ga | gb) if (ga or gb) else 0.0


def test_weekly_day_pillar_matches_extract_tu_tru_landmarks() -> None:
    for y, m, d in ((1900, 1, 1), (2000, 1, 1), (2026, 1, 1), (2027, 2, 6), (1990, 7, 1)):
        exp = extract_tu_tru(f"{y:04d}-{m:02d}-{d:02d}T12:00:00", "Asia/Ho_Chi_Minh")["pillars"]["day"]
        assert _compute_day_pillar(y, m, d) == (exp["stem"], exp["branch"])


def test_monthly_health_all_5_elements_distinct_and_clean() -> None:
    seen_mv: dict[str, dict] = {}
    seen_md: dict[str, str] = {}
    for bdt in _FIVE_DATES:
        base = extract_tu_tru(bdt, "Asia/Ho_Chi_Minh")
        mv = build_monthly_health_view({"pillars": base["pillars"]}, current_year=2027)
        el = mv["day_master_element"]
        assert len(mv["summary"]["loi_khuyen_chien_luoc"]) >= 4
        for m in mv["months"]:
            assert m["hanh_dong"][0] not in m["cross_chan_thuong"], (el, m["month_index"])
        md = render_monthly_view_markdown(mv)
        raw = json.dumps(mv, ensure_ascii=False) + "\n" + md
        for bad in ("Tổng quát", "Thái quá ngũ tạng nào", "KHÍ NGŨ TẠNG", "Quan Sát — ÁP LỰC", "Nhật chủ"):
            assert bad not in raw, (el, bad)
        seen_mv[el] = mv
        seen_md[el] = md
    assert set(seen_mv.keys()) == {"mộc", "hỏa", "thổ", "kim", "thủy"}

    els = sorted(seen_mv.keys())
    for i in range(len(els)):
        for j in range(i + 1, len(els)):
            a, b = els[i], els[j]
            ma, mb = seen_mv[a], seen_mv[b]
            assert _jaccard_4gram(" ".join(ma["summary"]["loi_khuyen_chien_luoc"]), " ".join(mb["summary"]["loi_khuyen_chien_luoc"])) < 0.45
            txt_a = " ".join(f"{m['level_meaning']} {' '.join(m['hanh_dong'])} {' '.join(m['tranh'])} {m['cross_chan_thuong']}" for m in ma["months"])
            txt_b = " ".join(f"{m['level_meaning']} {' '.join(m['hanh_dong'])} {' '.join(m['tranh'])} {m['cross_chan_thuong']}" for m in mb["months"])
            assert _jaccard_4gram(txt_a, txt_b) < 0.45, f"monthly months[] ({a},{b})"
            assert _jaccard_4gram(seen_md[a], seen_md[b]) < 0.45, f"monthly full MD ({a},{b})"
            assert _jaccard_4gram(json.dumps(ma["months"], ensure_ascii=False), json.dumps(mb["months"], ensure_ascii=False)) < 0.45, f"monthly months[] JSON ({a},{b})"
            assert _jaccard_4gram(json.dumps(ma, ensure_ascii=False), json.dumps(mb, ensure_ascii=False)) < 0.45, f"monthly full JSON ({a},{b})"


def test_weekly_plan_all_5_elements_distinct_and_clean() -> None:
    seen_wk: dict[str, dict] = {}
    seen_md: dict[str, str] = {}
    for bdt in _FIVE_DATES:
        wk = build_weekly_plan(bdt, "Asia/Ho_Chi_Minh", start_date="2027-02-06")
        md = render_weekly_markdown(wk)
        assert "Mood:" not in md and "Nhật chủ:" not in md and "KIM khắc Mộc" not in md
        assert "Dãn cơ" not in md and "ấm tim chân" not in md
        assert "Nhịp cảm xúc:" in md
        for d in wk.days:
            assert "hợp bản mệnh" not in d["mood"].lower()
            if d["chi_element"] == "hỏa":
                assert "23h–3h" not in d["reminder"]
        seen_wk[wk.day_master_element] = wk.to_dict()
        seen_md[wk.day_master_element] = md
    assert set(seen_wk.keys()) == {"mộc", "hỏa", "thổ", "kim", "thủy"}

    els = sorted(seen_wk.keys())
    for i in range(len(els)):
        for j in range(i + 1, len(els)):
            a, b = els[i], els[j]
            assert _jaccard_4gram(seen_md[a], seen_md[b]) < 0.45, f"weekly MD ({a},{b})"
            assert _jaccard_4gram(json.dumps(seen_wk[a], ensure_ascii=False), json.dumps(seen_wk[b], ensure_ascii=False)) < 0.45, f"weekly JSON ({a},{b})"
