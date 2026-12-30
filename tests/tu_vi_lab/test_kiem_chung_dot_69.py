"""Khóa tái lập Đợt 69: vét cạn `518.400` lá số cho `371` luật `nguyet_do_dieu_kien.json` & `122` luật `ham_so_han.json`."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-69-nguyet-do-ham-so-518k.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "35-KIEM-CHUNG-518400-LA-NGUYET-DO-VA-HAM-SO-HAN.md"


def test_dot69_json_invariants() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert d["total_charts"] == 518400
    assert d["total_stars_tracked"] == 74
    assert d["cross_check"] == {"random_charts": 300, "rule_checks": 147900, "mismatches": 0}

    nd = d["nguyet_do"]
    assert nd["total_rules"] == 371
    assert nd["total_rule_palace_pairs"] == 402
    assert nd["dead_count"] == 0
    assert nd["tu_hoa_diffs_count"] == 20 and nd["uses_hoa_pairs"] == 44
    assert nd["sang_diffs_count"] == 30 and nd["uses_sang_pairs"] == 31
    assert {x["id"] for x in nd["zero_drop_sang_pairs"]} == {1083253, 1083397}
    s1083253 = next(x for x in nd["sang_diffs"] if x["id"] == 1083253)
    assert s1083253["counts"] == {"": 1584, "toan_thu": 0, "trung_chau": 0, "tan_bien": 1584}
    s1083397 = next(x for x in nd["zero_drop_sang_pairs"] if x["id"] == 1083397)
    assert s1083397["counts"] == {"": 3744, "toan_thu": 1296, "trung_chau": 0, "tan_bien": 3744}

    hs = d["ham_so_han"]
    assert hs["total_rules"] == 122
    assert hs["dead_count"] == 0
    assert hs["tu_hoa_diffs_count"] == 8 and hs["uses_hoa_count"] == 20
    assert hs["sang_diffs_count"] == 20 and hs["uses_sang_count"] == 22
    assert [x["ma"] for x in hs["zero_drop_sang_rules"]] == [30015]
    s30015 = next(x for x in hs["sang_diffs"] if x["ma"] == 30015)
    assert s30015["counts"] == {"": 165888, "toan_thu": 0, "trung_chau": 44928, "tan_bien": 165888}
    # Verify tuan/triet multi-palace any_12 counts (2 palaces per chart)
    by_ma = {x["ma"]: x["counts"] for x in hs["sang_diffs"]}
    assert by_ma[30102] == {"": 380736, "toan_thu": 437760, "trung_chau": 389952, "tan_bien": 380736}
    assert by_ma[30103] == {"": 219456, "toan_thu": 144576, "trung_chau": 166464, "tan_bien": 219456}
    assert by_ma[30104] == {"": 377856, "toan_thu": 440640, "trung_chau": 397440, "tan_bien": 377856}
    assert by_ma[30105] == {"": 206784, "toan_thu": 139968, "trung_chau": 158976, "tan_bien": 206784}
    w30077 = next(x for x in hs["widest_10"] if x["ma"] == 30077)
    assert w30077["any_12"] == 518400
    r30113 = next(x for x in hs["rarest_10"] if x["ma"] == 30113)
    assert r30113["at_menh"] == 0 and r30113["any_12"] == 6798


def test_dot69_monograph_matches_key_numbers() -> None:
    md = MD_PATH.read_text(encoding="utf-8")
    for tok in (
        "518.400", "493", "371", "402", "122", "0 / 147.900", "182,67 s",
        "1083253", "1083397", "3.744", "1.296", "30015", "165.888", "44.928", "1.584",
        "30102", "380.736", "30103", "219.456", "30104", "377.856", "30105", "206.784",
        "1083305", "136.224", "75.744", "60.480",
        "30077", "30113", "6.798", "1083257", "17.280", "11.328",
        "30 / 31", "96,77%", "20 / 22", "90,91%", "20 / 44", "8 / 20",
        "190.368", "155.808", "328.280", "480", "5.184", "OAT",
    ):
        assert tok in md, f"Missing token {tok!r}"
    assert "Hai luật" not in md
