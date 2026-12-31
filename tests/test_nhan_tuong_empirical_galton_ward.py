# -*- coding: utf-8 -*-
"""Khóa số đo thực chứng lặp lại: Galton (1892), Ward (2018) & kiểm toán liên môn t_0 <-> t_now."""
from __future__ import annotations

import importlib.util
from pathlib import Path

_SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "scripts"
    / "nhan_tuong_lab"
    / "kiem_chung_thuc_chung_galton_ward.py"
)


def _load_lab():
    spec = importlib.util.spec_from_file_location("nt_lab_galton_ward", _SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_galton_wilson_ci_and_10_finger_binomial_distribution() -> None:
    lab = _load_lab()
    res = lab.run_benchmark()["galton_1892"]
    assert res["n_fingers"] == 5000
    assert res["rates_wilson_95"]["arch"]["wilson_95_pct"] == [5.85, 7.22]
    assert res["rates_wilson_95"]["loop"]["wilson_95_pct"] == [66.19, 68.78]
    assert res["rates_wilson_95"]["whorl"]["wilson_95_pct"] == [24.8, 27.23]
    assert abs(sum(res["whorl_10_finger_iid_pmf_pct"].values()) - 100.0) <= 0.1
    assert res["whorl_10_finger_iid_mean"] == 2.6
    assert res["whorl_10_finger_iid_sd"] == 1.39


def test_ward_2018_pinhole_curve_matches_doc_08_calibration() -> None:
    lab = _load_lab()
    curve = {r["distance_cm"]: r for r in lab.run_benchmark()["ward_2018_pinhole"]["curve"]}
    assert curve[30]["inflation_pct"] == 29.7
    assert curve[30]["blocked_by_50cm_gate"] is True
    assert curve[50]["blocked_by_50cm_gate"] is True
    assert curve[100]["blocked_by_50cm_gate"] is False
    assert curve[150]["inflation_pct"] == 0.0
    assert curve[200]["inflation_pct"] < 0.0


def test_cross_school_audit_zero_pii_zero_leaks_and_strict_hierarchy() -> None:
    lab = _load_lab()
    rows = {r["case"]: r for r in lab.run_benchmark()["cross_school_audit"]}
    assert len(rows) == 4
    assert rows["moc_tuvi_steady"]["bridges_count"] == 2
    assert rows["hoa_tired_selfie"]["selfie_blocked"] is True
    assert rows["hoa_tired_selfie"]["bridges_count"] >= 3
    assert rows["thuy_calm_balanced"]["bridges_count"] == 1
    assert rows["kim_no_t0"]["t0_provided"] is False
    for r in rows.values():
        assert r["storage_persisted"] is False
        assert r["biometric_vector_persisted"] is False
        assert r["leaks"] == []
        assert r["hierarchy_order"] == "Hình < Khí < Thần < Tâm"
