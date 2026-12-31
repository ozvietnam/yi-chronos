# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 152 — Chuyên khảo 37 (TN81–TN82):
Bảo chứng tính tất định, khớp số liệu JSON và bất biến toán học cho kiểm toán `phu_uc_route`
và `nguyen_luu_trace` trên `518.400` bộ hợp lệ, `386/219` dòng *Trích Thiên Tủy* và `61` lá *SVH*.
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_37 import run_all

_JSON = Path(__file__).resolve().parents[2] / "docs/nghien-cuu-bat-tu/so-lieu-dot-37.json"


def test_dot_37_matches_saved_json_and_invariants() -> None:
    saved = json.loads(_JSON.read_text(encoding="utf-8"))
    live = run_all(write=False)
    assert live == saved
    assert live["zero_pii"] is True
    assert live["zero_llm"] is True

    tn81 = live["tn81_exact_518400"]
    assert tn81["total_charts"] == 518400
    assert tn81["parity_checked_charts"] == 200
    assert sum(v["count"] for v in tn81["phu_uc_route"]["strength"].values()) == 518400
    assert sum(v["count"] for v in tn81["phu_uc_route"]["by_path"].values()) == 518400
    assert sum(v["count"] for v in tn81["nguyen_luu_trace"]["score_distribution"].values()) == 518400
    assert sum(v["count"] for v in tn81["nguyen_luu_trace"]["chain_length"].values()) == 518400

    tn82 = live["tn82_external_ttt_and_svh"]
    assert tn82["ttt_all_386"]["n_rows"] == 386
    assert tn82["ttt_first_219"]["n_rows"] == 219
    assert tn82["svh_61"]["n"] == 61
