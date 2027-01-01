# -*- coding: utf-8 -*-
"""Kiểm thử tính toán thực chứng 2D:4D & cảnh báo kênh bàn tay (Đợt 86)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import kiem_chung_2d4d_va_chi_tay as lab  # noqa: E402


def test_overlap_and_auc_match_normal_theory():
    rows = {r["cohen_d"]: r for r in lab.effect_overlap_table()}
    assert rows[0.35]["overlap_pct"] == 86.11
    assert rows[0.35]["auc_pct"] == 59.77
    assert rows[0.40]["overlap_pct"] == 84.15
    assert rows[0.40]["auc_pct"] == 61.14
    assert rows[0.46]["overlap_pct"] == 81.81
    assert rows[0.46]["auc_pct"] == 62.75


def test_self_measurement_attenuation_shrinks_weak_effects():
    rows = {r["r_true"]: r for r in lab.attenuation_table()}
    assert rows[0.10]["attenuation_factor"] == 0.6782
    assert rows[0.10]["r_obs"] == 0.0678
    assert rows[0.10]["r2_obs_pct"] == 0.46
    assert rows[0.20]["r2_obs_pct"] == 1.84


def test_synthetic_palm_audits_emit_guards_with_zero_leaks():
    audits = {a["case"]: a for a in lab.audit_synthetic_palm_cases()}
    assert len(audits) == 4
    for a in audits.values():
        assert a["leaks"] == [], f"{a['case']} còn lọt: {a['leaks']}"
        assert a["storage_persisted"] is False
        assert a["hierarchy_order"] == "Hình < Khí < Thần < Tâm"
    assert audits["right_self_measured"]["warning_count"] == 1
    assert audits["left_self_measured"]["warning_count"] == 2
    assert audits["right_calibrated_band"]["warning_count"] == 0
    assert audits["outlier_ratio"]["warning_count"] == 2
    assert audits["outlier_ratio"]["ratio"] == 1.286


def test_palm_channel_user_copy_has_no_english_parentheses():
    from engine.nhan_tuong.palm_channel import analyze_palm
    from engine.nhan_tuong.schemas import PalmInput

    out = analyze_palm(PalmInput())
    blob = " ".join(
        [
            *(v["symbol_vi"] for v in out["principal_lines"].values()),
            out["empirical_disclaimer_vi"],
        ]
    )
    for forbidden in ("Line of Heart", "Line of Head", "Line of Life", "lines of most frequent flexure", "Cheiro"):
        assert forbidden not in blob, f"Còn cụm tiếng Anh ở lời hiển thị bàn tay: {forbidden}"
