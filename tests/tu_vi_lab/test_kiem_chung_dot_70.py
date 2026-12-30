"""Khóa tái lập Đợt 70: vét cạn `518.400` lá số cho `767` luật `tan_bien_cung.json`, lỗi `#20489` & kiểm toán `luat_van_han.json`."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-70-tan-bien-lvh-518k.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "36-KIEM-CHUNG-518400-LA-TAN-BIEN-VA-LUAT-VAN-HAN.md"


def test_dot70_json_invariants() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert d["total_charts"] == 518400
    assert d["cross_check"] == {"random_charts": 300, "rule_checks": 230100, "mismatches": 0}

    tb = d["tan_bien_cung"]
    assert tb["total_rules"] == 767
    assert tb["dead_tuan_triet_count"] == 26
    assert tb["dead_non_tuan_triet_count"] == 0
    assert tb["uses_hoa_count"] == 31
    assert tb["tu_hoa_diffs_count"] == 18
    assert tb["page_jumps_count"] == 0

    b = d["bug_20489_empty_toi"]
    assert b["all_repo_empty_arg_bugs"] == [
        {"file": "tan_bien_cung.json", "ma": 20489, "cung": "tat_ach", "sao": "thai_am", "khi": "toi"}
    ]
    assert b["live_buggy_all_thai_am_tat_ach"] == 43200
    assert b["intended_toi_thai_am_tat_ach"] == 16992
    assert b["false_positive_bright_or_neutral_charts"] == 26208
    assert b["false_positive_pct"] == 60.67

    lvh = d["luat_van_han"]
    assert lvh["total_rules"] == 54
    assert lvh["total_bo"] == 22
    assert lvh["invalid_dk"] == []
    assert lvh["page_jumps_count"] == 1


def test_dot70_monograph_matches_key_numbers() -> None:
    md = MD_PATH.read_text(encoding="utf-8")
    for tok in (
        "518.400", "767", "26 / 767", "0 / 741", "0 / 230.100",
        "18 / 31", "20489", "43.200", "16.992", "26.208", "60,67%",
        "45.216", "44.928", "1.548", "2.412", "55,81%",
        "54", "22", "50054", "880", "50055", "146",
    ):
        assert tok in md, f"Missing token {tok!r}"
