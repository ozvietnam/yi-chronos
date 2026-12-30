# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 2 — Kiểm chứng Thần Số Học Pytago/Chaldean & chống ảo giác Barnum."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_than_so_barnum import DEFAULT_OUT, _wilson, run_audit


def test_wilson_fail_closed_under_30():
    res = _wilson(5, 29)
    assert res["ok"] is False and res["pct"] is None


def test_than_so_barnum_artifact_matches_live_computation():
    assert DEFAULT_OUT.is_file(), f"Thiếu {DEFAULT_OUT}"
    stored = json.loads(DEFAULT_OUT.read_text(encoding="utf-8"))
    live = run_audit()
    assert stored == live, "Artifact JSON lệch với run_audit() sống"
    assert stored["total_dates"] == 3652
    assert stored["synthetic_names_n"] == 120
    assert "PUBLIC-DOMAIN" in stored["license_scope"]
    assert "campbell" not in stored["license_scope"].lower()
    for key in (
        "master_number_11_22_33",
        "karmic_debt_13_14_16_19",
        "decoz_vs_shortcut_value_diverged",
        "karmic_hidden_by_shortcut",
        "pythagorean_vs_chaldean_expression_diverged",
        "decoz_per_part_vs_flat_name_diverged",
    ):
        blk = stored[key]
        assert blk["ok"] is True
        assert 0.0 <= blk["low"] <= blk["pct"] <= blk["high"] <= 100.0
    assert stored["pythagorean_vs_chaldean_expression_diverged"]["pct"] > 50.0
    jac = stored["reading_jaccard_barnum_9_dates"]
    assert jac["sample_life_paths"] == list(range(1, 10))
    assert 0.0 <= jac["mean"] <= 1.0
    assert 0.0 <= jac["string_values_only"]["mean"] <= 1.0
    assert 0.0 <= jac["varied_names_string_values_only"]["mean"] <= 1.0


def test_run_audit_small_1_year_fast():
    r = run_audit(1990, 1)
    assert r["total_dates"] == 365
    assert sum(r["life_path_distribution"].values()) == 365
