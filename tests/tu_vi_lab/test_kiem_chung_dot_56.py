"""Kiểm thử Đợt 56: khóa snapshot & bất biến của `muc_trung_chau_q2.json` và `trung_chau_hoa_dieu.json`."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-56-muc-q2-hoa-dieu.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "30-KIEM-TOAN-MUC-TRUNG-CHAU-Q2-VA-HOA-DIEU.md"


def test_dot56_muc_q2_metrics() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    mq = d["muc_trung_chau_q2"]
    assert mq["total_entries"] == 223
    assert mq["ch4_entries"] == 60
    assert mq["ch5_entries"] == 163
    assert mq["non_monotonic_pages"] == 0
    assert mq["dup_muc"] == []
    assert mq["page_star_mismatches"] == 0
    assert mq["ch4_star_chi_covered"] == 168
    assert mq["ch4_dup_star_chi"] == 0
    assert mq["ch4_invalid_dual_combos"] == []
    assert mq["ch5_cung_sao_covered"] == 163
    assert len(mq["ch5_missing_cung_sao"]) == 5
    pages_by_muc = {m["muc"]: m["found_page"] for m in mq["ch5_missing_verified_in_book"]}
    assert pages_by_muc == {
        "5.2.8": 562,
        "5.4.9": 635,
        "5.6.11": 712,
        "5.11.12": 864,
        "5.11.13": 865,
    }


def test_dot56_hoa_dieu_exhaustive_metrics() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    hd = d["trung_chau_hoa_dieu"]
    assert hd["total_rules"] == 65
    assert hd["unique_pairs"] == 37
    assert hd["dup_ma"] == []
    assert hd["total_charts_scanned"] == 518_400
    assert hd["crosscheck_charts"] == 200
    assert hd["crosscheck_mismatches"] == 0
    assert hd["zero_hits_trung_chau"] == []
    assert hd["zero_hits_mac_dinh"] == [40045]
    assert len(hd["page_jumps"]) == 1
    assert hd["page_jumps"][0]["from_ma"] == 40049
    assert hd["page_jumps"][0]["to_ma"] == 40050

    sc = hd["school_coverage"]
    assert sc["trung_chau"]["covered"] == 37
    assert sc["trung_chau"]["unique_pairs"] == 39
    assert sc["trung_chau"]["extra_in_hd"] == []
    assert sc["mac_dinh"]["covered"] == 36

    by_ma = {r["ma"]: r for r in hd["per_rule"]}
    assert by_ma[40030]["hits_trung_chau"] == 552
    assert by_ma[40045]["hits_mac_dinh"] == 0
    assert by_ma[40045]["hits_trung_chau"] == 103_680
    assert by_ma[40047]["hits_mac_dinh"] == 9_216
    assert by_ma[40047]["hits_trung_chau"] == 4_752
    assert sum(1 for r in hd["per_rule"] if r["hits_mac_dinh"] != r["hits_trung_chau"]) == 4


def test_dot56_monograph_tokens() -> None:
    md = MD_PATH.read_text(encoding="utf-8")
    for tok in (
        "223", "168 / 168", "163 / 168", "5.2.8", "5.4.9", "5.6.11", "5.11.12", "5.11.13",
        "44", "65", "37 / 39", "518.400", "40030", "552", "40045", "103.680", "40049", "40050",
        "Tả Phù", "Tả Phụ",
    ):
        assert tok in md, f"Missing token {tok!r}"
