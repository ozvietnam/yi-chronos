# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 164 — Chuyên khảo 02 Phong Thủy (PT4–PT5, Đại Tam Nguyên 1864–2043)."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.phong_thuy_lab.kiem_chung_phi_tinh_180y import run_all

_JSON = Path(__file__).resolve().parents[1] / "docs/nghien-cuu-phong-thuy/so-lieu-phi-tinh-180y.json"


def test_phi_tinh_180y_matches_saved_json_and_invariants() -> None:
    saved = json.loads(_JSON.read_text(encoding="utf-8"))
    live = run_all(write=False)
    assert live == saved
    assert live["zero_pii"] is True
    assert live["zero_llm"] is True
    assert live["total_years"] == 180
    assert live["total_charts"] == 2160
    assert live["total_outer_cells"] == 17280
    assert live["lo_shu_invariants"]["all_equal_15"] is True
    assert live["bat_trach_z2_cubed"]["symmetry_errors"] == 0

    pt4 = live["pt4_flag_base_rates"]
    assert sum(v["count"] for v in pt4["dirty_outer_palaces_per_chart"].values()) == 2160
    assert sum(v["years"] for v in pt4["nhi_ngu_events_per_year"].values()) == 180
    assert pt4["charts_with_nhi_ngu"]["count"] == 420

    pt5 = live["pt5_palace_asymmetry_and_2027"]
    assert pt5["by_palace"]["6"]["dirty_charts"] == 1200
    assert len(pt5["year_2027_nhi_ngu_events"]) == 3
