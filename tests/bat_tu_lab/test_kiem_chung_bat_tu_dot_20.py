# -*- coding: utf-8 -*-
"""Kiểm thử tái lập Đợt 117 — Chuyên khảo 20 (TN46–TN47)."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_20 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-20.json"


def test_dot20_json_reproducible_without_disk_write() -> None:
    before_bytes = _JSON.read_bytes()
    before_mtime_ns = _JSON.stat().st_mtime_ns
    expected = json.loads(before_bytes.decode("utf-8"))
    actual = run_all()
    assert _JSON.read_bytes() == before_bytes
    assert _JSON.stat().st_mtime_ns == before_mtime_ns
    assert actual == expected
    assert actual["zero_pii"] is True
    assert actual["zero_llm"] is True

    sites = actual["tn46_sites_360"]
    assert len(sites) == 3
    for s in sites:
        assert sum(s["grade_counts_360"].values()) == 360
        assert s["summer_solstice_sun_side"] == "Bắc"
        assert s["dong_tu_vs_tay_tu"]["band_gap_dong_minus_tay"] > 20.0

    bt = actual["tn47_bat_trach_group"]
    assert bt["z2_cubed"]["pairs_checked"] == 64
    assert bt["z2_cubed"]["symmetry_errors"] == 0
    assert bt["all_8_cung_phi_verified"] == 8
