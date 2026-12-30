"""Kiểm thử hồi quy Đợt 106 — Chuyên khảo 50: Ngũ Hành sao_tai_cung() × 3 bảng độ sáng (168 ô)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.tu_vi_lab.kiem_chung_dot_106_ngu_hanh_168_va_paradigm import run_sweep  # noqa: E402

JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-106-ngu-hanh-168-va-paradigm.json"
MD_PATH = ROOT / "docs/nghien-cuu-tu-vi/50-NGU-HANH-SAO-TAI-CUNG-VS-3-BANG-DO-SANG-168-O.md"


def test_dot106_json_matches_live_sweep() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    live = run_sweep()
    saved_cmp = {k: v for k, v in saved.items() if k != "elapsed_sec"}
    live_cmp = {k: v for k, v in live.items() if k != "elapsed_sec"}
    assert saved_cmp == live_cmp

    assert saved["sao_tai_cung_168"]["ghi_chu_lech_count"] == 45
    assert saved["sao_tai_cung_168"]["by_type"] == {
        "mieu_vuong_nhung_hanh_nghich": 29,
        "ham_lac_nhung_hanh_thuan": 16,
    }
    pb = saved["permutation_by_book"]
    assert pb["toan_thu"]["thuan_vs_nghich"]["survives_bonf_within_star"] is True
    assert pb["toan_thu"]["dong_hanh_vs_rest"]["survives_bonf_within_star"] is True
    assert pb["trung_chau"]["dong_hanh_vs_rest"]["survives_bonf_within_star"] is True
    assert pb["tan_bien"]["thuan_vs_nghich"]["survives_bonf_within_star"] is False
    assert pb["tan_bien"]["dong_hanh_vs_rest"]["survives_bonf_within_star"] is False

    p60 = saved["paradigm_60_hoa_giap"]
    assert p60["bac_tuoi_dist"] == {"1": 12, "2": 12, "3": 12, "4": 12, "5": 12}
    assert p60["tam_hop_loc_ton_true"] == 12
    assert p60["nhan_cung_hits_out_of_168"] == 15


def test_dot106_report_cites_exact_numbers() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    md = MD_PATH.read_text(encoding="utf-8")
    for token in (
        "20.000",
        "0,008333",
        "+22,27 pp",
        "0,00765",
        "+20,43 pp",
        "0,0061",
        "+24,87 pp",
        "0,00605",
        "+11,75 pp",
        "0,153692",
        "0,029099",
        "29 / 1 / 4",
        "24 / 1 / 9",
        "28 / 5 / 1",
        "45 / 168",
        "26,79%",
        "12 / 60",
        "15 / 168",
    ):
        assert token in md, f"Thiếu số liệu trong báo cáo: {token}"
    assert " s`**" in md
    assert saved["elapsed_sec"] >= 0
