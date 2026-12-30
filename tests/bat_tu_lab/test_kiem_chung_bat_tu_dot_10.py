# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 10 — Ma trận năm 2027: Thần Số 11/2, Lập Xuân vs Tết & 10 Nhật Chủ × 30 ngày Giêng."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_10 import OUT_JSON, run_dot_10


def test_dot10_artifact_matches_live_computation() -> None:
    assert OUT_JSON.is_file(), f"Thiếu {OUT_JSON}"
    stored = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    live = run_dot_10()
    assert stored == live, "so-lieu-dot-10.json lệch với run_dot_10() sống"
    assert stored["zero_pii"] is True
    assert stored["zero_llm"] is True


def test_dot10_key_invariants() -> None:
    d = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    ts = d["than_so_2027"]
    assert ts["universal_year_keep_master"] == 11
    assert ts["universal_year_single"] == 2
    assert ts["n_month_day_combos"] == 366
    assert ts["hidden_master_count_366"] == 38
    assert ts["hidden_master_breakdown_366"] == {"11": 9, "22": 27, "33": 2}
    assert ts["century_1900_1999_n"] == 36524
    assert ts["century_1900_1999_hidden_master_count"] == 3800

    lx = d["lap_xuan_vs_tet_2020_2030"]
    assert lx["n_years"] == 11
    assert lx["lap_xuan_before_tet_count"] == 5
    assert lx["year_2027"]["tet_date"] == "2027-02-06"
    assert lx["year_2027"]["tet_minus_lap_xuan_days"] == 2

    nc = d["nhat_chu_thang_gieng_2027"]
    assert nc["n_days"] == 30
    assert nc["exact_3_days_per_stem"] is True
    assert nc["n_hoang_dao"] == 16
    assert nc["n_flagged_ky"] == 11
    assert nc["element_vs_hoang_dao_chi2_df4"] == 1.875
    assert nc["element_vs_hoang_dao_p_approx"] == 0.7587
    for dm_info in nc["by_day_master"].values():
        assert dm_info["unique_thap_than_count"] == 10
        assert all(v == 3 for v in dm_info["per_thap_than_total"].values())
