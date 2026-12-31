# -*- coding: utf-8 -*-
"""Kiểm thử tái lập Đợt 125 — Chuyên khảo 24 (TN54–TN55)."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_24 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-24.json"


def test_dot24_json_reproducible_without_disk_write() -> None:
    before_bytes = _JSON.read_bytes()
    before_mtime_ns = _JSON.stat().st_mtime_ns
    expected = json.loads(before_bytes.decode("utf-8"))
    actual = run_all()
    assert _JSON.read_bytes() == before_bytes
    assert _JSON.stat().st_mtime_ns == before_mtime_ns
    assert actual == expected
    assert actual["zero_pii"] is True
    assert actual["zero_llm"] is True

    t54 = actual["tn54_branch_relations"]
    assert t54["n_tuples"] == 20736
    assert t54["total_charts"] == 518400
    assert sum(t54["distinct_branch_counts"].values()) == 20736
    assert t54["luc_xung_any"]["tuples"] == t54["luc_hop_any"]["tuples"] == t54["luc_hai_any"]["tuples"]
    assert t54["tam_hop_full3"]["tuples"] == t54["tam_hoi_full3"]["tuples"]

    t55 = actual["tn55_stem_hop_and_polarity"]
    assert t55["total_charts"] == 518400
    assert t55["iid_uniform_4_stems_count"] == 4630
    assert t55["iid_uniform_4_stems_pct"] == 46.3
    assert t55["pair_independence_approx_pct"] == 46.86
    assert abs(t55["shift_vs_iid_pp"]) <= 0.02
    assert t55["thuan_duong_4_stems"]["charts"] == t55["thuan_am_4_stems"]["charts"]
