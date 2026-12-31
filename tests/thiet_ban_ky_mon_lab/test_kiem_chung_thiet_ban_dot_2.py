# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 163 — Chuyên khảo 03 Thiết Bản (TB4–TB5)."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.thiet_ban_ky_mon_lab.kiem_chung_thiet_ban_dot_2 import run_all

_JSON = Path(__file__).resolve().parents[2] / "docs/nghien-cuu-thiet-ban-ky-mon/so-lieu-thiet-ban-dot-2.json"


def test_thiet_ban_dot_2_matches_saved_json_and_invariants() -> None:
    saved = json.loads(_JSON.read_text(encoding="utf-8"))
    live = run_all(write=False)
    assert live == saved
    assert live["zero_pii"] is True
    assert live["zero_llm"] is True

    tb4 = live["tb4_khoi_so_tables"]
    assert tb4["ban_menh_distinct"] == 750
    assert tb4["complement_pairs_verified"] == 749
    assert tb4["hex_by_khac_missing"] == ["正刻|700"]
    assert tb4["fix_940_zhengke_700"]["resolved_zhengke_700"] == "遁"
    assert tb4["offsets_288"]["complete_4_cats"] + tb4["offsets_288"]["incomplete_count"] == 288
    assert tb4["luu_nien_letter_age"]["odd_1_79_hits"] == 800
    assert tb4["luu_nien_letter_age"]["even_2_80_hits"] == 800

    tb5 = live["tb5_cross_school_vs_bat_tu"]
    assert tb5["nap_am_match_60"] == 60
    assert all(v == 24 for v in tb5["ngu_am_120_distribution"].values())
    assert tb5["cung_menh_agree_144"] == 0
