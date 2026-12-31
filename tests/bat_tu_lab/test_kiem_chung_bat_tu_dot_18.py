# -*- coding: utf-8 -*-
"""Kiểm thử tái lập Đợt 114 — Chuyên khảo 18 (TN42–TN43)."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_18 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-18.json"


def test_dot18_json_reproducible_and_invariants() -> None:
    before_bytes = _JSON.read_bytes()
    before_mtime_ns = _JSON.stat().st_mtime_ns
    expected = json.loads(before_bytes.decode("utf-8"))
    actual = run_all()
    assert _JSON.read_bytes() == before_bytes
    assert _JSON.stat().st_mtime_ns == before_mtime_ns
    assert actual == expected
    assert actual["zero_pii"] is True
    assert actual["zero_llm"] is True

    t50 = actual["tn42_tiet_50y"]
    assert t50["n_years"] == 50
    assert t50["n_intervals"] == 600
    assert 365.24 <= t50["sum_mean_days_year"] <= 365.25
    assert t50["longest_month"]["mean_days"] > t50["shortest_month"]["mean_days"]
    assert t50["mean_gap_days"] > 1.8

    s27 = actual["tn42_scan_2027"]
    assert s27["n_cases"] == 365 * 12 * 2
    assert sum(s27["age_distribution_tron_gio"].values()) == s27["n_cases"]
    assert sum(s27["age_distribution_hai_dau"].values()) == s27["n_cases"]
    assert sum(s27["gap_distribution_hai_minus_tron"].values()) == s27["n_cases"]
    assert set(int(k) for k in s27["gap_distribution_hai_minus_tron"]).issubset({0, 1})

    t43 = actual["tn43_textbook_55"]
    assert t43["repo_baseline_matches_vn"] is True
    assert t43["vn_adr0040"]["n_cases"] == 55
    assert t43["shanghai_utc8"]["n_cases"] == 55
    vn = t43["vn_adr0040"]
    assert vn["both_exact"] + vn["tron_only_exact"] + vn["hai_only_exact"] + vn["neither_exact"] == 55
    assert 0.0 < vn["mcnemar_exact_p_two_sided"] <= 1.0
