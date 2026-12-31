# -*- coding: utf-8 -*-
"""Kiểm thử tái lập Đợt 121 — Chuyên khảo 22 (TN50–TN51)."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_22 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-22.json"


def test_dot22_json_reproducible_without_disk_write() -> None:
    before_bytes = _JSON.read_bytes()
    before_mtime_ns = _JSON.stat().st_mtime_ns
    expected = json.loads(before_bytes.decode("utf-8"))
    actual = run_all()
    assert _JSON.read_bytes() == before_bytes
    assert _JSON.stat().st_mtime_ns == before_mtime_ns
    assert actual == expected
    assert actual["zero_pii"] is True
    assert actual["zero_llm"] is True

    t50 = actual["tn50_thap_than_518400"]
    assert t50["total_charts"] == 518400
    assert sum(t50["year_stem_counts"].values()) == 518400
    assert sum(t50["month_stem_counts"].values()) == 518400
    assert sum(t50["hour_stem_counts"].values()) == 518400
    assert t50["hour_stem_max_over_min"] == 1.0
    assert t50["hour_per_dm_max_min_ratio"] == 2.0
    assert t50["hour_stem_chi2_vs_uniform_df9"] == 0.0

    t51 = actual["tn51_element_missing_518400"]
    assert t51["total_charts"] == 518400
    assert sum(t51["n_missing_elements_distribution"].values()) == 518400
    assert t51["has_all_5_elements_count"] + t51["missing_at_least_1_count"] == 518400
    assert t51["other_4_vs_tho_missing_ratio"] > 1.5
