# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Đợt 31 (vá Ca 301 V4 — BT-P1-01, BT-P1-02, BT-P2-01):
1. Đông Y (`health_monthly_view`, `health_synthesis`, `am_duong_can_bang`) không còn rò
   `Day Master`, `Iron Rule`, `KHÔNG predict` hay Markdown `**...**` trong chuỗi văn bản thường.
2. 4 tệp từ điển `data/than_so/master/` không còn `present BOTH` hay `Iron Rule #...`.
3. `get_merged_monographs()` không trả `school_label_vi` dạng `snake_case` (`dai_luc_nham`, `thai_at`, `than_so`).
"""
from __future__ import annotations

from pathlib import Path

from engine.bat_tu.cast import cast_bat_tu
from engine.dong_y.am_duong_can_bang import evaluate_am_duong_can_bang
from engine.dong_y.health_monthly_view import build_monthly_health_view, render_monthly_view_markdown
from engine.dong_y.health_synthesis import build_health_synthesis, render_synthesis_markdown
from engine.yi_wiki.strata12_packs import get_merged_monographs

_REPO_ROOT = Path(__file__).resolve().parents[1]


def test_bt_p1_01_dong_y_clean_vietnamese() -> None:
    bt = cast_bat_tu(birth_datetime_local="1985-03-14T09:30:00", gender="nam", timezone="Asia/Ho_Chi_Minh")
    tu_tru = bt["tu_tru"]
    mv = build_monthly_health_view(tu_tru, current_year=2026)
    mv_md = render_monthly_view_markdown(mv)
    for txt in (mv["summary"]["tong_quat"], mv["paradigm_note"], mv_md):
        assert "Day Master" not in txt
        assert "Iron Rule" not in txt
        assert "predict" not in txt.lower()

    syn = build_health_synthesis("1985-03-14T09:30:00", "Asia/Ho_Chi_Minh", current_year=2026)
    syn_md = render_synthesis_markdown(syn)
    assert "**" not in syn.overall_paradigm
    assert "Day Master" not in syn.overall_paradigm
    assert "Day Master" not in syn_md
    assert "Iron Rule" not in syn_md
    assert "predict" not in syn_md.lower()

    ad = evaluate_am_duong_can_bang(tu_tru)
    assert "Iron Rule" not in ad.iron_rule_note
    assert "predict" not in ad.iron_rule_note.lower()


def test_bt_p1_02_than_so_master_json_clean() -> None:
    for rel in (
        "data/than_so/master/interpretation_principles.json",
        "data/than_so/master/balliett_tone_color.json",
        "data/than_so/master/chaldean_compound_numbers.json",
        "data/than_so/master/cycles.json",
    ):
        raw = (_REPO_ROOT / rel).read_text(encoding="utf-8")
        assert "present BOTH" not in raw, rel
        assert "Iron Rule" not in raw, rel


def test_bt_p2_01_no_snake_case_school_label_vi() -> None:
    monos = get_merged_monographs()
    assert monos
    for m in monos:
        lbl = str(m.get("school_label_vi") or "")
        assert "_" not in lbl, (m.get("slug"), lbl)
