# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 11 — Bát Trạch Cung Phi, Phi Tinh Đinh Mùi 2027 & Tỷ lệ nền cảnh báo 8 hướng chu kỳ 36 năm."""
from __future__ import annotations

import json

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_11 import OUT_JSON, run_dot_11


def test_dot11_artifact_matches_live_computation() -> None:
    assert OUT_JSON.is_file(), f"Thiếu {OUT_JSON}"
    stored = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    live = run_dot_11()
    assert stored == live, "so-lieu-dot-11.json lệch với run_dot_11() sống"
    assert stored["zero_pii"] is True
    assert stored["zero_llm"] is True


def test_dot11_key_invariants() -> None:
    d = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    t27 = d["tn27_bat_trach_symmetry"]
    assert t27["total_3x3_magic_squares_in_9_factorial"] == 8
    assert t27["z2_cubed_group"]["pairs_checked"] == 64
    assert t27["z2_cubed_group"]["symmetry_errors"] == 0
    assert t27["z2_cubed_group"]["all_quai_have_4_cat_4_hung"] is True
    assert t27["exact_9_year_cycle_2020_2028"]["nam"]["tay"] == 5
    assert t27["exact_9_year_cycle_2020_2028"]["nam"]["dong"] == 4
    assert t27["exact_9_year_cycle_2020_2028"]["nữ"]["tay"] == 5
    assert t27["exact_9_year_cycle_2020_2028"]["nữ"]["dong"] == 4

    t28 = d["tn28_phi_tinh_2027_overlap"]
    assert t28["year"] == 2027
    assert t28["year_center_star"] == 9
    assert t28["van"] == 9
    assert t28["flagged_dirs_count_of_8"] + t28["clean_dirs_count_of_8"] == 8
    assert t28["cat_pairs_total"] == 32
    assert t28["dong_tu_clean_cat_of_16"] + t28["tay_tu_clean_cat_of_16"] == (32 - t28["cat_pairs_flagged"])

    t29 = d["tn29_36_year_warning_base_rate"]
    assert t29["cycle_len_lcm_9_12"] == 36
    assert sum(t29["flagged_count_histogram"].values()) == 36
    assert 0 <= t29["min_flagged_of_8"] <= t29["max_flagged_of_8"] <= 8
