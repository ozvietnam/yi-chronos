"""Kiểm thử hồi quy Đợt 98 — Chuyên khảo 47: hop_tuoi_dau_nam (3.600 cặp) & hop_hon.py (518.400 lá)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.tu_vi_lab.kiem_chung_dot_98_hop_hon_6phai_3600 import run_sweep  # noqa: E402

JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-98-hop-hon-6phai-3600.json"
MD_PATH = ROOT / "docs/nghien-cuu-tu-vi/47-HOP-HON-TRUC-CUONG-NHU-VA-HOP-TUOI-3600-CAP.md"


def test_dot98_json_matches_live_sweep() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    live = run_sweep()
    saved_cmp = {k: v for k, v in saved.items() if k != "elapsed_sec"}
    live_cmp = {k: v for k, v in live.items() if k != "elapsed_sec"}
    assert saved_cmp == live_cmp

    ht = saved["hop_tuoi_3600_pairs"]
    assert ht["total_pairs"] == 3600
    assert ht["asymmetric_pairs"] == 0
    assert ht["mean_symmetry_index"] == 0.5417
    assert ht["band"]["tuong_tro_cao"]["count"] == 1160
    assert ht["band"]["can_bang_trung_tinh"]["count"] == 1950
    assert ht["band"]["can_giao_tiep_kheo"]["count"] == 490

    cn = saved["cuong_nhu_518k"]
    assert cn["total_charts"] == 518400
    assert cn["menh_classification"]["cuong"]["count"] == 202176
    assert cn["menh_classification"]["nhu"]["count"] == 158976
    assert cn["menh_classification"]["hon_hop"]["count"] == 71424
    assert cn["menh_classification"]["vcd"]["count"] == 85824
    assert cn["phu_the_hoa_loc"]["count"] == 43056

    gap = saved["build_la_so_input_cuc_gap_demo"]
    assert gap["build_la_so_input_has_cuc_key"] is False
    assert gap["cuc_delta_missed"] == 4


def test_dot98_report_cites_exact_numbers() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    md = MD_PATH.read_text(encoding="utf-8")
    for token in (
        "3.600",
        "+0,5417",
        "1.160",
        "1.950",
        "490",
        "32,2222%",
        "13,6111%",
        "2,37×",
        "202.176",
        "158.976",
        "71.424",
        "85.824",
        "43.056",
        "8,3056%",
        "43.200",
        "build_la_so_input_has_cuc_key",
        f"{saved['elapsed_sec']:.2f}".replace(".", ",") + " s",
    ):
        assert token in md, f"Thiếu số liệu trong báo cáo: {token}"
