"""Kiểm thử Đợt 6 (`TN16–TN17`): khóa chặt số liệu so-lieu-dot-6.json & báo cáo 06."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "so-lieu-dot-6.json"
REPORT_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "06-KIEM-CHUNG-LUC-THONG-KE-N300-BENH-THUOC-VA-KIEM-TOAN-12-MO-DUN.md"


def _load() -> dict:
    assert JSON_PATH.exists(), f"Missing {JSON_PATH}"
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def test_dot6_meta_and_n300_balance_guard() -> None:
    d = _load()
    assert d["meta"]["batch"] == "dot-6"
    assert d["meta"]["seed"] == 20270102
    assert d["meta"]["mc_perms"] == 20_000
    t16b = d["tn16b_n300_blind_test"]
    assert t16b["n_total"] == 300
    assert t16b["n_van_nghe"] == 150 and t16b["n_quan_chinh_khoa"] == 150
    assert t16b["all_deceased_le_2015"] is True
    assert t16b["birth_year_balance"]["balanced_p_gt_030"] is True
    assert t16b["birth_year_balance"]["mann_whitney_p"] > 0.90
    assert t16b["power_analysis_adr_0002"]["mde_auroc_80pct_power"] < 0.65


def test_tn16a_benh_thuoc_bug_and_n300_null() -> None:
    d = _load()
    t16a = d["tn16a_h7_and_benh_thuoc"]
    assert t16a["hardcoded_false_bug_confirmed"] is True
    assert t16a["svh_independent"]["benh_thuoc_raw_grades"]["quý"] == 0.0
    assert t16a["ttt_reference"]["benh_thuoc_raw_grades"]["quý"] == 0.0
    assert t16a["background_10k"]["benh_thuoc_lab_fixed_grades"]["quý"] > 0.04
    assert t16a["svh_vs_bg_suc_dung_than_mw_p"] > 0.50

    models = d["tn16b_n300_blind_test"]["models"]
    assert models["M6_battu_ridge_loocv_26d"]["loocv_auroc"] == 0.5377
    assert models["M7_combined_bt_hl_ridge_loocv"]["loocv_auroc"] == 0.5084
    assert models["M5_suc_dung_than_and_benh_thuoc"]["spearman_r_vs_bt_diff"] < 0.0
    assert all(not m.get("passes_bonf", False) for m in models.values() if "passes_bonf" in m)
    assert models["M6_battu_ridge_loocv_26d"]["passes_bonf_stratified"] is False
    assert models["M7_combined_bt_hl_ridge_loocv"]["passes_bonf_stratified"] is False


def test_tn17_modules_errata_and_report_consistency() -> None:
    t17 = _load()["tn17_life_modules_and_errata"]
    assert t17["so_doi_song_ty_le_audit"]["total_clauses"] == 249
    assert t17["so_doi_song_ty_le_audit"]["clauses_100pct"][0]["code"] == "hn_nam_chi_ngay"
    lx = t17["gieo_duyen_audit"]["lap_xuan_150y"]
    assert lx["mismatch_can_chi_days"] == 5194
    assert lx["mismatch_can_chi_annual_pct"] == 9.48
    assert t17["gieo_duyen_audit"]["bat_trach_asymmetry"]["tay_share_pct"] > 55.0
    assert t17["gieo_duyen_audit"]["positivity_bias_2000_profiles"]["marriage_years_any_positive_rate"] == 1.0
    assert t17["suc_khoe_and_hoa_giai_audit"]["suc_khoe_warning_count_distribution_200"] == {"2": 200}

    em = t17["classical_errata_manifest"]
    assert em["total_charts_in_manifest"] == 19
    assert em["charts_with_hamming1_repair"] == 16

    rep = REPORT_PATH.read_text(encoding="utf-8")
    for token in (
        "0.9363", "0.6346", "0.5377", "0.5084", "-0.0478",
        "0.66751", "38.67%", "5.27%", "9.48%", "55.83%", "44.17%", "16 / 19",
    ):
        assert token in rep, f"Report 06 missing verified metric {token!r}"


def test_cohort_constant_clean_and_no_local_paths():
    import pathlib
    import sys
    import pytest
    pytest.importorskip("scipy")
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "scripts" / "bat_tu_lab"))
    import kiem_chung_bat_tu_dot_6 as dot6
    assert len(dot6.NEW_COHORT_200) == 200
    assert all(row[6] <= 2015 for row in dot6.NEW_COHORT_200)
    ids = [row[0] for row in dot6.NEW_COHORT_200]
    names = [row[1].lower() for row in dot6.NEW_COHORT_200]
    assert len(ids) == len(set(ids))
    assert len(names) == len(set(names))
    for p in list(pathlib.Path("docs/nghien-cuu-bat-tu").glob("*.md")) + list(pathlib.Path("scripts/bat_tu_lab").glob("*.py")):
        assert "/Users/" not in p.read_text(encoding="utf-8"), str(p)
