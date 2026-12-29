"""Kiểm thử Đợt 4 (`TN12–TN13`): khóa chặt số liệu so-lieu-dot-4.json & báo cáo 04."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "so-lieu-dot-4.json"
REPORT_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "04-KIEM-MU-TIM-GIO-SINH-VA-LOI-BAT-BIEN-12-CANH.md"


def _load() -> dict:
    assert JSON_PATH.exists(), f"Missing {JSON_PATH}"
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def test_dot4_meta_and_privacy_guard() -> None:
    d = _load()
    assert d["meta"]["batch"] == "dot-4"
    assert d["meta"]["seed"] == 20261231
    assert d["meta"]["mc_perms"] == 20_000
    assert d["tn12b_blind_historical_36"]["all_deceased_le_2015"] is True
    assert d["tn12b_blind_historical_36"]["n_cohort"] == 36
    details = d["tn12b_blind_historical_36"]["by_prior"]["khong"]["details_khong"]
    assert len(details) == 36
    assert all(row["death_year"] <= 2015 for row in details)


def test_tn12a_oracle_and_blind_pairs() -> None:
    a = _load()["tn12a_oracle_and_noise"]
    assert a["n_days"] == 500
    assert a["oracle_by_prior"]["khong"]["top1"] == 0.92
    assert a["oracle_by_prior"]["khong"]["top2"] == 1.0
    assert a["oracle_by_prior"]["khong"]["ece_top1"] > 0.5
    assert a["days_with_blind_pair"] == 488
    assert a["noise_curve_khong"]["err_0"]["top1"] > a["noise_curve_khong"]["err_50"]["top1"]


def test_tn12b_and_12c_ablation_integrity() -> None:
    d = _load()
    bp = d["tn12b_blind_historical_36"]["by_prior"]
    assert bp["khong"]["slot_top1_hits"] == 5
    assert bp["luc"]["slot_top1_hits"] == 18
    assert bp["gan"]["slot_top1_hits"] == 20
    assert all(bp[k]["passes_bonferroni"] is False for k in ("khong", "luc", "gan"))
    cfg = d["tn12c_multischool_ablation"]["configs"]
    assert cfg["tu_vi_only"]["mrr"] > cfg["tu_vi_plus_bat_tu"]["mrr"]
    assert cfg["tu_vi_only"]["mrr"] > cfg["tu_vi_plus_ha_lac"]["mrr"]
    assert cfg["tu_vi_only"]["mrr"] > cfg["combined_all_3"]["mrr"]


def test_tn13_invariant_core_and_report_consistency() -> None:
    d = _load()
    t13 = d["tn13_invariant_core"]
    assert t13["n_dates"] == 3000
    assert t13["slots_13_total_charts"] == 39_000
    c12 = t13["categorical_layers_12_slots_00_to_22"]
    assert c12["day_nap_am"]["exact_day_invariance_rate"] >= 0.99
    assert c12["dieu_hau_hanh_dau"]["exact_day_invariance_rate"] >= 0.98
    assert c12["dung_than_element"]["noon_12_error_rate"] >= 0.45
    assert c12["hl_tien_thien"]["noon_12_error_rate"] >= 0.85
    assert t13["than_sat_per_star_summary"]["n_bat_bien_gio"] == 3
    assert t13["so_doi_song_clauses_summary"]["n_invariant_ge_99pct"] == 32

    rep = REPORT_PATH.read_text(encoding="utf-8")
    for token in (
        "92.00%", "0.6232", "5/36", "18/36", "20/36",
        "0.3103", "50.06%", "89.80%", "90.67%", "98.83%",
        "Âm Dương Xô Lệch", "Thập Ác Đại Bại", "Khôi Cương",
    ):
        assert token in rep, f"Report 04 missing verified metric {token!r}"
