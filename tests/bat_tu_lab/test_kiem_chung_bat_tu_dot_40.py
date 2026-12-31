# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 160 — Chuyên khảo 40 (TN87–TN88):
Bảo chứng tính tất định, khớp số liệu JSON và bất biến toán học trên toàn bộ `518.400` bộ
cho `benh_thuoc_detector.py` và `3.600 / 100 / 144` tầng tĩnh của `compatibility.py`.
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_40 import run_all

_JSON = Path(__file__).resolve().parents[2] / "docs/nghien-cuu-bat-tu/so-lieu-dot-40.json"


def test_dot_40_matches_saved_json_and_invariants() -> None:
    saved = json.loads(_JSON.read_text(encoding="utf-8"))
    live = run_all(write=False)
    assert live == saved
    assert live["zero_pii"] is True
    assert live["zero_llm"] is True
    assert live["total_charts"] == 518_400

    tn87 = live["tn87_benh_thuoc_518400"]
    assert sum(v["count"] for v in tn87["grades"].values()) == 518_400
    assert sum(v["count"] for v in tn87["benh_count_per_chart"].values()) == 518_400
    assert tn87["ttt_all_386"]["n_rows"] == 386
    assert tn87["ttt_first_219"]["n_rows"] == 219

    tn88 = live["tn88_compatibility_exact_static"]
    assert sum(v["count"] for v in tn88["nap_am_3600"]["counts"].values()) == 3600
    assert sum(v["count"] for v in tn88["day_master_100"]["counts"].values()) == 100
    assert sum(v["count"] for v in tn88["cung_phoi_144"]["score_delta_counts"].values()) == 144
    assert tn88["cung_phoi_144"]["mean_score_delta"] == 0.0
    assert tn88["static_3_layer_expected_score"] == 0.8
