# -*- coding: utf-8 -*-
"""Kiểm thử tái lập Đợt 118 — Chuyên khảo 21 (TN48–TN49)."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_21 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-21.json"


def test_dot21_json_reproducible_without_disk_write() -> None:
    before_bytes = _JSON.read_bytes()
    before_mtime_ns = _JSON.stat().st_mtime_ns
    expected = json.loads(before_bytes.decode("utf-8"))
    actual = run_all()
    assert _JSON.read_bytes() == before_bytes
    assert _JSON.stat().st_mtime_ns == before_mtime_ns
    assert actual == expected
    assert actual["zero_pii"] is True
    assert actual["zero_llm"] is True

    t48 = actual["tn48_algebra_and_tang_can"]
    assert t48["tu_kho_de_vuong_count"] == 0
    assert t48["tu_chinh_de_vuong_count"] == 5
    j60 = t48["jiazi_60_self_seated"]
    assert j60["positive_count"] + j60["zero_count"] + j60["negative_count"] == 60
    assert sum(j60["phase_counts"].values()) == 60

    t49 = actual["tn49_hoa_tho_vs_thuy_tho"]
    assert t49["changed_cells_120"] == 24
    assert t49["phase_shift_steps_mod12"] == 6
    assert len(t49["earth_jiazi_rows"]) == 12
