"""Kiểm thử Đợt 63: khóa snapshot quét vét cạn `518.400` lá cho `toan_thu_q3_sau.json`."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-63-toan-thu-q3-sau-518k.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "33-KIEM-CHUNG-518400-LA-TOAN-THU-Q3-SAU.md"


def test_dot63_toan_thu_q3_sau_518k_snapshot() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert d["total_charts_scanned"] == 518_400
    assert d["crosscheck_charts"] == 200
    assert d["crosscheck_mismatches"] == 0
    assert d["the_count"] == 60
    assert d["zero_hits_mac_dinh"] == []
    assert d["zero_hits_trung_chau"] == []
    assert d["nang_loi_che_count"] == 9
    assert d["empty_khi_rules"] == [50051, 50055, 50056]
    assert len(d["the_page_jumps"]) == 2
    assert d["school_diff_count"] == 1
    assert d["school_diffs"][0]["ma"] == 50040
    assert d["school_diffs"][0]["hits_mac_dinh"] == 1632
    assert d["school_diffs"][0]["hits_trung_chau"] == 1440

    by_ma = {r["ma"]: r for r in d["per_rule"]}
    assert by_ma[50010]["hits_mac_dinh"] == 144
    assert by_ma[50051]["hits_mac_dinh"] == 43_200
    assert by_ma[50055]["hits_mac_dinh"] == 43_200
    assert by_ma[50056]["hits_mac_dinh"] == 43_200
    assert by_ma[50053]["hits_mac_dinh"] == 33_576
    assert by_ma[50052]["hits_mac_dinh"] == 28_800

    assert d["nam_count"] == 100
    assert d["nam_page_jumps"] == []
    assert d["nam_bad_chi"] == []
    assert d["nam_empty_sao"] == []
    assert d["nam_empty_loi"] == []


def test_dot63_monograph_tokens() -> None:
    md = MD_PATH.read_text(encoding="utf-8")
    for tok in (
        "518.400", "60", "100", "50010", "144", "50051", "50055", "50056", "43.200",
        "50040", "1.632", "1.440", "-192", "50050", "50052", "toan_thu",
    ):
        assert tok in md, f"Missing token {tok!r}"
