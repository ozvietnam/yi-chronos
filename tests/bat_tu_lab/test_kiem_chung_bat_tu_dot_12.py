# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 12 — Đối sánh 3 công thức Đường Đời & phân bố nền Thần Số 1900–2050."""
from __future__ import annotations

import json

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_12 import OUT_JSON, run_dot_12


def test_dot12_artifact_matches_live_computation() -> None:
    assert OUT_JSON.is_file(), f"Thiếu {OUT_JSON}"
    stored = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    live = run_dot_12()
    assert stored == live, "so-lieu-dot-12.json lệch với run_dot_12() sống"
    assert stored["zero_pii"] is True
    assert stored["zero_llm"] is True


def test_dot12_key_invariants() -> None:
    d = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    assert d["n_days"] == 55152
    t30 = d["tn30_method_divergence"]
    # Đồng dư mod 9 bất biến: 0/55.152 ngày lệch số đơn
    assert t30["diff_single_digit_mod9_count"] == 0
    assert t30["diff_master_only_digit_string_count"] == t30["diff_digit_string_count"]
    assert t30["diff_master_only_unit_sum_count"] == t30["diff_unit_sum_count"]

    t31 = d["tn31_base_rates"]
    assert sum(v["count"] for v in t31["life_path_dist"].values()) == 55152
    for c_key in ("C1", "C2", "C3", "C4"):
        assert sum(v["count"] for v in t31["challenges_0_to_8"][c_key].values()) == 55152
    for p_key in ("P1", "P2", "P3", "P4"):
        assert sum(v["count"] for v in t31["pinnacles"][p_key].values()) == 55152
