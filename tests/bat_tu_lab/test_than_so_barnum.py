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
    assert jac["single_number_1_to_9_jaccard"]["mean"] < 0.45
    assert jac["single_number_all_12_jaccard"]["mean"] < 0.45
    assert jac["role_matched_varied_names"]["mean_across_roles"] < 0.45
    assert "bridges" in jac["role_matched_varied_names"]["by_role"]
    assert jac["warning_gt_0_65"] is True
    assert jac["role_matched_warning_gt_0_65"] is False
    assert jac["system_label_present"] is True


def test_describe_compact_and_system_labels():
    from engine.than_so.cast import cast_than_so
    from engine.than_so.interpretation import compose_reading, describe_compact

    c0 = describe_compact(0)
    assert c0["value"] == 0 and c0["keywords"] == [] and c0["is_master"] is False
    c11 = describe_compact(11)
    assert c11["value"] == 11 and c11["is_master"] is True and "plain_vi" not in c11

    py = cast_than_so("AN THANH LE", "1990-01-08", system="pythagorean", target_year=2027, as_of="2027-02-06")["reading"]
    assert py["system"] == "pythagorean" and "Balliett" in py["system_label_vi"]
    assert "predict" not in py["cycles_hint"].lower()
    ch = cast_than_so("AN THANH LE", "1990-01-08", system="chaldean", include_chaldean=False, target_year=2027, as_of="2027-02-06")["reading"]
    assert ch["system"] == "chaldean" and "1926" in ch["system_label_vi"] and "Pythagorean" in ch["system_label_vi"]
    fb = compose_reading(py_core := cast_than_so("AN THANH LE", "1990-01-08", system="pythagorean", target_year=2027, as_of="2027-02-06")["core"], system="unknown")
    assert fb["system"] == "pythagorean" and py_core["life_path"]["value"] >= 1


def test_run_audit_small_1_year_fast():
    r = run_audit(1990, 1)
    assert r["total_dates"] == 365
    assert sum(r["life_path_distribution"].values()) == 365
