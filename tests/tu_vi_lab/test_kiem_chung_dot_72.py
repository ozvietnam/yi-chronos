"""Khóa tái lập Đợt 72: vét cạn `518.400` lá số cho `1.173` luật `trung_chau_q1.json`."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-72-trung-chau-q1-518k.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "37-KIEM-CHUNG-518400-LA-TRUNG-CHAU-Q1.md"


def test_dot72_json_invariants() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert d["total_charts"] == 518400
    assert d["total_rules"] == 1173
    assert d["total_stars_tracked"] == 55
    assert d["khong_the_co_count"] == 13
    assert d["cross_check"] == {"random_charts": 300, "rule_checks": 351900, "mismatches": 0}
    assert d["dead_by_tu_hoa_school"] == {
        "trung_chau": [], "mac_dinh": [71185], "toan_thu_gian_the": [], "thien_luong": [71185],
    }
    assert d["tu_hoa_diffs_count"] == 46 and d["uses_hoa_count"] == 180
    assert d["sang_diffs_count"] == 89 and d["uses_sang_count"] == 99
    assert [x["ma"] for x in d["zero_drop_sang_rules"]] == [70696, 70974, 71009]
    assert d["page_jumps_count"] == 20 and d["dups_count"] == 19
    assert d["rarest_10"][0]["ma"] == 71131 and d["rarest_10"][0]["so_la"] == 48


def test_dot72_monograph_matches_key_numbers() -> None:
    md = MD_PATH.read_text(encoding="utf-8")
    for tok in (
        "518.400", "1.173", "55", "0 / 351.900", "34,72 s",
        "71185", "8.928", "4.464", "46 / 180", "25,56%", "89 / 99", "89,90%",
        "70696", "70974", "71009", "13.824", "7.200", "3.744",
        "21.312", "28.800", "4.896", "5,88×", "71131", "48 / 518.400", "71179", "71039",
    ):
        assert tok in md, f"Missing token {tok!r}"
