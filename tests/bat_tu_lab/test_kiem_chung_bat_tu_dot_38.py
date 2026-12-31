# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 156 — Chuyên khảo 38 (TN83–TN84):
Bảo chứng tính tất định, khớp số liệu JSON và bất biến toán học cho kiểm định *Cái đầu* / *Tiết cước*,
*Thương quan kiến Quan*, *Quan sát hỗn tạp* và `suc_dung_than`.
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_38 import run_all

_JSON = Path(__file__).resolve().parents[2] / "docs/nghien-cuu-bat-tu/so-lieu-dot-38.json"


def test_dot_38_matches_saved_json_and_invariants() -> None:
    saved = json.loads(_JSON.read_text(encoding="utf-8"))
    live = run_all(write=False)
    assert live == saved
    assert live["zero_pii"] is True
    assert live["zero_llm"] is True

    tn83 = live["tn83_cai_dau_tiet_cuoc"]
    assert sum(v["count"] for v in tn83["base_60_hoa_giap"].values()) == 60
    assert sum(v["n"] for v in tn83["by_5_types_all"].values()) == tn83["n_rows_full_pair"]

    tn84 = live["tn84_tqgq_qsht_and_sdt"]
    b = tn84["base_518400"]
    assert b["total_charts"] == 518400
    assert b["visible_3_stems"]["tqgq"]["count"] == (
        b["visible_3_stems"]["tqgq_co_tai"]["count"] + b["visible_3_stems"]["tqgq_khong_tai"]["count"]
    )
    assert b["surface_plus_hidden"]["tqgq"]["count"] == (
        b["surface_plus_hidden"]["tqgq_co_tai"]["count"] + b["surface_plus_hidden"]["tqgq_khong_tai"]["count"]
    )
    assert tn84["ttt_all_386"]["n_rows"] == 386
    assert tn84["ttt_first_219"]["n_rows"] == 219
