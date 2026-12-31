# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 157 — Chuyên khảo 39 (TN85–TN86):
Bảo chứng tính tất định, khớp số liệu JSON và bất biến toán học trên toàn bộ `518.400` bộ
cho `cach_cuc.py`, đối chiếu `tong_cach_route.py` và `lay_cung.py`.
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_39 import run_all

_JSON = Path(__file__).resolve().parents[2] / "docs/nghien-cuu-bat-tu/so-lieu-dot-39.json"


def test_dot_39_matches_saved_json_and_invariants() -> None:
    saved = json.loads(_JSON.read_text(encoding="utf-8"))
    live = run_all(write=False)
    assert live == saved
    assert live["zero_pii"] is True
    assert live["zero_llm"] is True
    assert live["total_charts"] == 518_400
    assert live["parity_checked_tc_fast"] == 586

    tn85 = live["tn85_cach_cuc_and_special_overlap"]
    assert sum(v["count"] for v in tn85["standard_10_patterns"].values()) == 518_400
    assert tn85["thau"]["true"]["count"] + tn85["thau"]["false"]["count"] == 518_400
    assert sum(v["count"] for v in tn85["cung_lo_extra_count"].values()) == 518_400
    assert sum(v["count"] for v in tn85["special_by_type_518400"].values()) == 518_400
    assert sum(v["count"] for v in tn85["tong_cach_route_518400"].values()) == 518_400
    # Đối chiếu chéo bất biến với Chuyên khảo 36 (so-lieu-dot-36.json: 8.965 bộ Tòng)
    tc = tn85["tong_cach_route_518400"]
    assert tc["TÒNG_TÀI"]["count"] == 1199
    assert tc["TÒNG_SÁT"]["count"] == 1112
    assert tc["TÒNG_VƯỢNG"]["count"] == 2524
    assert tc["TÒNG_CƯỜNG"]["count"] == 4130
    assert tc["none"]["count"] == 518_400 - 8965
    ov = tn85["overlap_518400"]
    assert ov["neither"] + ov["only_nhan_cach_dac_biet"] + ov["only_route_tong_cach"] + ov["both"] == 518_400
    assert ov["union"] == ov["only_nhan_cach_dac_biet"] + ov["only_route_tong_cach"] + ov["both"]
    assert tn85["svh_61"]["n"] == 61
    assert tn85["ttt_all_386"]["n_rows"] == 386
    assert tn85["ttt_first_219"]["n_rows"] == 219

    tn86 = live["tn86_lay_cung_exact"]
    assert sum(v["count"] for v in tn86["nap_am_720_year_month"].values()) == 720
    assert all(v["count"] == 43_200 for v in tn86["cung_menh_12_branches"].values())
