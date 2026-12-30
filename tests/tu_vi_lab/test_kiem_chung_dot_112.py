"""Kiểm thử hồi quy Đợt 112 — Chuyên khảo 53: tách đôi Nhật–Nguyệt & 12 chính tinh trên 168 ô."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.tu_vi_lab.kiem_chung_dot_112_doi_cung_nhat_nguyet import run_sweep  # noqa: E402

JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-112-doi-cung-nhat-nguyet.json"
MD_PATH = ROOT / "docs/nghien-cuu-tu-vi/53-DINH-LY-TACH-DOI-NHAT-NGUYET-VA-12-SAO-168-O.md"


def test_dot112_json_matches_live_sweep() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    live = run_sweep()
    saved_cmp = {k: v for k, v in saved.items() if k != "elapsed_sec"}
    live_cmp = {k: v for k, v in live.items() if k != "elapsed_sec"}
    assert saved_cmp == live_cmp

    bb = saved["by_book"]
    assert bb["toan_thu"]["non_luminaries_12_even_symmetry"]["same_pairs"] == 48
    assert bb["toan_thu"]["non_luminaries_12_even_symmetry"]["perfect_stars_out_of_12"] == 10
    assert bb["toan_thu"]["non_luminaries_12_even_symmetry"]["survives_bonf"] is True
    assert bb["trung_chau"]["non_luminaries_12_even_symmetry"]["same_pairs"] == 42
    assert bb["trung_chau"]["non_luminaries_12_even_symmetry"]["survives_bonf"] is True
    assert bb["tan_bien"]["non_luminaries_12_even_symmetry"]["same_pairs"] == 61
    assert bb["tan_bien"]["non_luminaries_12_even_symmetry"]["survives_bonf"] is True
    assert bb["trung_chau"]["luminaries_2_odd_antisymmetry"]["opposite_polarity_pairs"] == 6
    assert bb["trung_chau"]["luminaries_2_odd_antisymmetry"]["sun_vs_moon_same_branch_opposite"] == "7/7"


def test_dot112_report_cites_exact_numbers() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    md = MD_PATH.read_text(encoding="utf-8")
    for token in (
        "0,008333",
        "48 / 50",
        "96,0%",
        "10 / 12",
        "0,0001",
        "42 / 46",
        "91,3%",
        "0,00015",
        "61 / 67",
        "91,04%",
        "0,00005",
        "80,0%",
        "7 / 7",
        "9 / 10",
        "0,073996",
        "0,034898",
        "0,061447",
    ):
        assert token in md, f"Thiếu số liệu trong báo cáo: {token}"
    assert " s`**" in md
    assert saved["elapsed_sec"] >= 0
