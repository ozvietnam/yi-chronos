"""Kiểm thử toàn vẹn nghiên cứu thực chứng Kỳ Môn Độn Giáp (Mũi 2 — KM1..KM3)."""
from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_ROOT / "scripts" / "thiet_ban_ky_mon_lab"))

from _cohort_100 import HISTORICAL_COHORT_100
km_cast = importlib.import_module("engine.ky_mon.cast")

DATA_PATH = _ROOT / "docs" / "nghien-cuu-thiet-ban-ky-mon" / "so-lieu-ky-mon.json"


def _load() -> dict:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def test_km_json_integrity_and_historical_safety():
    d = _load()
    assert d["mc_perms"] == 20_000
    assert d["km1_space_and_astronomy"]["n_timestamps_scanned"] == 10_000
    assert len(HISTORICAL_COHORT_100) == 100
    assert all(row[5] <= 2015 for row in HISTORICAL_COHORT_100)


def test_km1_astronomy_precision_and_chabu_zhirun_divergence():
    km1 = _load()["km1_space_and_astronomy"]
    assert km1["chabu_vs_zhirun"]["disagreement_rate"] > 0.35
    drift = km1["sxtwl_vs_jpl_de440s"]
    assert drift["n_solar_terms_checked"] == 240
    assert drift["within_1_minute_rate"] == 1.0
    assert drift["mean_abs_drift_seconds"] < 30.0
    assert km1["end_of_month_hour23_bug"]["failed"] == 0


def test_km2_phi_dieu_bug_fixed_while_history_preserved():
    """Đã vá lỗi `engine/ky_mon/cast.py:225`: `丙 + 壬` KHÔNG còn gắn nhầm Phi Điểu; `丙 + 戊` vẫn khớp."""
    assert not any(c["name"] == "Phi Điểu Trật Huyệt" for c in km_cast.detect_cach_cuc({"坎": "丙"}, {"坎": "壬"}))
    assert any(c["name"] == "Phi Điểu Trật Huyệt" for c in km_cast.detect_cach_cuc({"坎": "丙"}, {"坎": "戊"}))

    km2 = _load()["km2_base_rates_and_bugs"]
    pd = km2["phi_dieu_trat_huyet_bug"]
    assert pd["inflation_factor"] > 5.0
    assert pd["bug_board_rate"] > 0.50
    assert pd["true_mau_only_board_rate"] < 0.12
    assert km2["personal_reading_hardcoded_leakage"]["always_100pct_count"] == 10


def test_km3_historical_null_result():
    km3 = _load()["km3_historical_n100_blind_test"]
    assert km3["bonferroni_alpha"] == pytest.approx(0.0125, abs=1e-6)
    for key, res in km3["tests"].items():
        assert res["rejected_H0"] is False, f"{key} unexpectedly rejected H0"
        assert res["p_two_sided"] > 0.05
