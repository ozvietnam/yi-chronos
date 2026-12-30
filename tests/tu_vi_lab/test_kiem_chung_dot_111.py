"""Kiểm thử hồi quy Đợt 111 — Chuyên khảo 52: 4 cấu trúc ẩn trong 3 bảng độ sáng (168 ô)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.tu_vi_lab.kiem_chung_dot_111_4_cau_truc_168 import run_sweep  # noqa: E402

JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-111-4-cau-truc-168.json"
MD_PATH = ROOT / "docs/nghien-cuu-tu-vi/52-KIEM-DINH-4-CAU-TRUC-AN-BANG-DO-SANG-168-O.md"


def test_dot111_json_matches_live_sweep() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    live = run_sweep()
    saved_cmp = {k: v for k, v in saved.items() if k != "elapsed_sec"}
    live_cmp = {k: v for k, v in live.items() if k != "elapsed_sec"}
    assert saved_cmp == live_cmp

    bb = saved["by_book"]
    assert bb["tan_bien"]["S1_doi_cung_cung_cuc"]["survives_bonf"] is True
    assert bb["trung_chau"]["S1_doi_cung_cung_cuc"]["survives_bonf"] is True
    assert bb["tan_bien"]["S1_doi_cung_cung_cuc"]["same_pairs"] == 63
    assert bb["trung_chau"]["S1_doi_cung_cung_cuc"]["same_pairs"] == 42
    assert bb["toan_thu"]["S1_doi_cung_cung_cuc"]["same_pairs"] == 50
    for b in ("toan_thu", "trung_chau", "tan_bien"):
        assert bb[b]["S2_cung_am_duong"]["survives_bonf"] is False
        assert bb[b]["S3_tu_mo_vs_con_lai"]["survives_bonf"] is False
        assert bb[b]["S4_dong_hanh_tam_hop_cuc"]["survives_bonf"] is False


def test_dot111_report_cites_exact_numbers() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    md = MD_PATH.read_text(encoding="utf-8")
    for token in (
        "0,004167",
        "50/60",
        "83,33%",
        "0,011749",
        "42/52",
        "80,77%",
        "0,0013",
        "63/79",
        "79,75%",
        "0,00005",
        "0,679266",
        "0,940103",
        "0,068597",
        "0,242988",
        "BÁC BỎ",
    ):
        assert token in md, f"Thiếu số liệu trong báo cáo: {token}"
    assert " s`**" in md
    assert saved["elapsed_sec"] >= 0
