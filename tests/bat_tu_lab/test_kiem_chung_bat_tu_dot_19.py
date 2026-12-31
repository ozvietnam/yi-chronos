# -*- coding: utf-8 -*-
"""Kiểm thử tái lập Đợt 115 — Chuyên khảo 19 (TN44–TN45)."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_19 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-19.json"


def test_dot19_json_reproducible_without_disk_write() -> None:
    before_bytes = _JSON.read_bytes()
    before_mtime_ns = _JSON.stat().st_mtime_ns
    expected = json.loads(before_bytes.decode("utf-8"))
    actual = run_all()
    assert _JSON.read_bytes() == before_bytes
    assert _JSON.stat().st_mtime_ns == before_mtime_ns
    assert actual == expected
    assert actual["zero_pii"] is True
    assert actual["zero_llm"] is True

    g = actual["tn44_geometry_360"]
    assert g["n_points"] == 36000
    assert sum(g["status_counts"].values()) == 36000
    assert g["sym_180_status_match_pct"] == 100.0
    assert g["sym_180_tam_nguyen_long_match_pct"] == 100.0
    assert sum(g["son_24_hanh_counts"].values()) == 24
    assert sum(g["son_24_tam_nguyen_long_counts"].values()) == 24
    assert g["analytic_degrees"]["any_flagged_border_deg"] == 144.0

    d = actual["tn45_declination_and_noise"]
    assert len(d["declination_scenarios"]) == 6
    assert len(d["gaussian_compass_noise"]["rows"]) == 4
    for row in d["gaussian_compass_noise"]["rows"]:
        assert row["flip_son_given_flagged_pct"] > row["flip_son_given_chinh_huong_pct"]
