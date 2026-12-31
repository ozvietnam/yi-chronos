# -*- coding: utf-8 -*-
"""Kiểm thử tái lập Đợt 124 — Chuyên khảo 23 (TN52–TN53)."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_23 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-23.json"


def test_dot23_json_reproducible_without_disk_write() -> None:
    before_bytes = _JSON.read_bytes()
    before_mtime_ns = _JSON.stat().st_mtime_ns
    expected = json.loads(before_bytes.decode("utf-8"))
    actual = run_all()
    assert _JSON.read_bytes() == before_bytes
    assert _JSON.stat().st_mtime_ns == before_mtime_ns
    assert actual == expected
    assert actual["zero_pii"] is True
    assert actual["zero_llm"] is True

    t52 = actual["tn52_surface_vs_tang_can"]
    assert t52["total_charts"] == 518400
    assert t52["surface_missing_any_count"] == 359932
    assert t52["full_missing_any_count"] < t52["surface_missing_any_count"]
    assert sum(t52["full_n_missing_dist"].values()) == 518400
    for info in t52["by_element"].values():
        assert info["full_missing_count"] + info["rescued_by_tang_can_count"] == info["surface_missing_count"]

    t53 = actual["tn53_tuan_khong_vong"]
    assert t53["total_charts"] == 518400
    assert len(t53["weeks"]) == 6
    assert sum(t53["hit_count_dist"].values()) == 518400
    assert t53["matches_independent_baseline"] is True
