# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 150 — Chuyên khảo 36 (TN79–TN80):
Bảo chứng tính tất định, khớp số liệu JSON và bất biến toán học cho kiểm toán 3 mô-đun sống
(`tong_cach_route`, `vuong_suy_dao_nghich`, `nu_menh`) trên `518.400` bộ, `61` lá Thiệu Vĩ Hoa
và `386` / `219` lời bình *Trích Thiên Tủy*.
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_36 import run_all

_JSON = Path(__file__).resolve().parents[2] / "docs/nghien-cuu-bat-tu/so-lieu-dot-36.json"


def test_dot_36_matches_saved_json_and_invariants() -> None:
    saved = json.loads(_JSON.read_text(encoding="utf-8"))
    live = run_all(write=False)
    assert live == saved
    assert live["zero_pii"] is True
    assert live["zero_llm"] is True

    tn79 = live["tn79_live_modules_518400"]
    assert tn79["total_charts"] == 518400
    assert tn79["tong_cach_route"]["total_is_tong"] == sum(
        v["count"] for v in tn79["tong_cach_route"]["by_path"].values()
    )
    assert tn79["vuong_suy_dao_nghich"]["total_triggered"] == sum(
        v["count"] for v in tn79["vuong_suy_dao_nghich"]["by_state"].values()
    )
    nm = tn79["nu_menh_exact_518400"]
    assert nm["phong_luu_fixed_ty_kien"]["count"] >= nm["phong_luu_buggy_ti_kien"]["count"]
    assert nm["phong_luu_missed_count"] == (
        nm["phong_luu_fixed_ty_kien"]["count"] - nm["phong_luu_buggy_ti_kien"]["count"]
    )
    assert nm["ty_kien_typo_bug"]["dead_keys"] == ["Tỉ Kiên", "Tỉ Kiếp", "Kiêu Thần"]

    tn80 = live["tn80_external_svh_61_and_ttt_386"]
    assert tn80["svh_61"]["all_61"]["n"] == 61
    assert tn80["svh_61"]["ch5_40"]["n"] + tn80["svh_61"]["ch13_15"]["n"] + tn80["svh_61"]["ch23_6"]["n"] == 61
    assert tn80["ttt_386"]["all_386"]["n_rows"] == 386
    assert tn80["ttt_386"]["first_219"]["n_rows"] == 219
