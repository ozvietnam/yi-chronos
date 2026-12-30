"""Kiểm thử hồi quy Đợt 105 — Chuyên khảo 49: phi_hoa() & _thuong_su_canh_bao() (518.400 lá)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.tu_vi_lab.kiem_chung_dot_105_phi_hoa_thuong_su_518k import run_sweep  # noqa: E402

JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-105-phi-hoa-thuong-su-518k.json"
MD_PATH = ROOT / "docs/nghien-cuu-tu-vi/49-PHI-HOA-TU-HOA-TRUNG-PHUNG-VA-THIEN-THUONG-SU-518K.md"


def test_dot105_json_matches_live_sweep() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    live = run_sweep()
    saved_cmp = {k: v for k, v in saved.items() if k != "elapsed_sec"}
    live_cmp = {k: v for k, v in live.items() if k != "elapsed_sec"}
    assert saved_cmp == live_cmp
    assert saved["cross_check_live"]["mismatches"] == 0

    for phai, th in saved["tu_hoa_518k_by_school"].items():
        assert th["total_charts"] == 518400
        assert th["zero_tu_hoa"] == 0, f"{phai} có lá 0 Tự Hóa"
        assert th["by_hoa"]["Quyền"] == 518400

    tp3 = saved["trung_phung_layer_combos"]["three_layers_1000_triples"]
    assert tp3["mac_dinh"]["any_trung_phung"]["count"] == 988
    assert tp3["trung_chau"]["any_trung_phung"]["count"] == 994
    assert tp3["thien_luong"]["song_ky"]["count"] == 298

    ts = saved["thuong_su_518k"]
    assert ts["total_charts"] == 518400
    assert ts["no_boc_thien_thuong"]["count"] == 242760
    assert ts["tat_ach_thien_su"]["count"] == 242760
    assert ts["any_of_two"]["count"] == 358800
    assert ts["both_palaces"]["count"] == 126720


def test_dot105_report_cites_exact_numbers() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    md = MD_PATH.read_text(encoding="utf-8")
    for token in (
        "518.400",
        "4,0111",
        "4,0089",
        "4,0078",
        "98,8%",
        "99,4%",
        "40,2%",
        "29,8%",
        "25,6%",
        "21,4%",
        "242.760",
        "46,8287%",
        "358.800",
        "69,2130%",
        "126.720",
        "24,4444%",
    ):
        assert token in md, f"Thiếu số liệu trong báo cáo: {token}"
    assert " s`**" in md
    assert saved["elapsed_sec"] >= 0
