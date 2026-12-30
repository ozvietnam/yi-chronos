"""Khóa tái lập Đợt 66: vét cạn `518.400` lá số cho `1.807` luật *Toàn Thư* Q1–Q3 & chứng minh 3 luật chết mới + lỗi `toi:*`."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-66-toan-thu-q123-518k.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "34-KIEM-CHUNG-518400-LA-TOAN-THU-Q1-Q2-Q3.md"


def test_dot66_json_invariants_and_new_findings() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert d["total_charts"] == 518400
    assert d["total_rules"] == 1807
    assert d["cross_check"] == {"random_charts": 300, "rule_checks": 542100, "mismatches": 0}
    assert d["q1_khong_the_co_proof"]["checked"] == 4
    assert d["q1_khong_the_co_proof"]["all_verified"] is True

    s = d["summary"]
    assert s["q1"]["total_rules"] == 289 and s["q1"]["dead_count"] == 0
    assert s["q2_menh"]["total_rules"] == 393 and s["q2_menh"]["dead_mas"] == [175, 270]
    assert s["q2_han"]["total_rules"] == 71 and s["q2_han"]["dead_count"] == 0
    assert s["q3"]["total_rules"] == 1054
    assert s["q3"]["dead_mas"] == [10018, 10081, 10082, 10102, 10228, 10229, 10341, 10453, 10700, 10793, 10921]

    nf = d["new_findings"]
    assert nf["q3_10081_10082_invariants"]["dk_minus_vx_mod12"] == [1]
    assert nf["q3_10081_10082_invariants"]["dkp_plus_vx_mod12"] == [9]
    assert nf["q3_10081_10082_invariants"]["dk_plus_vk_mod12"] == [3]
    assert nf["q3_10081_10082_invariants"]["vk_minus_dkp_mod12"] == [5]
    assert nf["q3_10081_10082_invariants"]["vx_meets_dk_or_dkp_hours"] == []
    assert nf["q3_10081_10082_invariants"]["vk_meets_dk_or_dkp_hours"] == []
    assert nf["q3_10102_hoa_linh_same_palace"]["matching_pairs_of_144"] == 0
    assert nf["q2_han_272_tautology"]["tv_anchors_missing_sat_pha_tham"] == []

    b = nf["q1_60260_toi_wildcard_bug"]
    assert len(b["palaces_with_2plus_dark_stars"]) == 4
    assert b["live_buggy_eq1_charts"] == 5088
    assert b["silently_dropped_ge2_charts"] == 1224
    assert b["intended_ge1_charts"] == 6312
    assert b["dropped_pct_of_intended"] == 19.39

    assert d["tu_hoa_school_diffs_count"] == 156
    assert d["sang_school_tested_count"] == 138
    assert d["sang_school_diffs_count"] == 122
    assert d["sang_60260_in_diffs"] is True
    assert d["sang_60260_counts_toi_any"] == {"toan_thu": 6312, "": 11352, "trung_chau": 6936, "tan_bien": 11352}
    assert d["hoa_and_sang_overlap"] == [60047, 60087, 10459, 10817]


def test_dot66_monograph_matches_key_numbers() -> None:
    md = MD_PATH.read_text(encoding="utf-8")
    for tok in (
        "518.400", "1.807", "0 / 542.100", "10081", "10082", "10102",
        "1.224", "6.312", "19,39%", "156", "122 / 138", "88,41%", "4.896", "28.800",
        "60.768", "41.472", "44.928", "0 / 144", "11.352", "6.936",
    ):
        assert tok in md, f"Missing token {tok!r}"
    assert "118 / 138" not in md
    assert "85,51%" not in md
