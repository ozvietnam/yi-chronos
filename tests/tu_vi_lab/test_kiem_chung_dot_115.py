"""Kiểm thử hồi quy Đợt 115 — Chuyên khảo 54: nhóm đối xứng D12 (Z2×Z2), 15 cặp trục đối cung & Thái Âm Thìn–Tuất."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-115.json"
MD_PATH = ROOT / "docs/nghien-cuu-tu-vi/54-NHOM-DOI-XUNG-D12-KLEIN4-VA-15-CAP-TRUC-168-O.md"


def test_dot115_json_and_report_consistency() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    md = MD_PATH.read_text(encoding="utf-8")

    assert d["meta"]["n_perm"] == 50_000
    assert d["meta"]["seed"] == 115
    assert d["tan_bien_thai_am_identity_am_2mi_eq_am_ip6"] == "12/12"

    # 1. Exact 180° survives Bonferroni_18 in all 3 books
    for bk, expected in (("toan_thu", (46, 66)), ("tan_bien", (61, 72)), ("trung_chau", (44, 72))):
        s = d["books"][bk]["exact_180_summary"]
        assert (s["match"], s["total"]) == expected
        sh6 = next(x for x in d["books"][bk]["cyclic_shifts"] if x["d"] == 6)
        assert sh6["survives_bonf18"] is True
        for x in d["books"][bk]["cyclic_shifts"]:
            if x["d"] != 6:
                assert x["survives_bonf18"] is False

    # 2. Tân Biên k=2/k=8 Z2×Z2 survives Bonferroni_36 (incl. excl Thìn–Tuất p5, NOT p4)
    tb = d["books"]["tan_bien"]
    k2_tb = next(x for x in tb["reflections_all"] if x["k"] == 2)
    k8_tb = next(x for x in tb["reflections_all"] if x["k"] == 8)
    assert (k2_tb["match"], k2_tb["total"], k2_tb["survives_cond_bonf36"]) == (32, 60, True)
    assert (k8_tb["match"], k8_tb["total"], k8_tb["survives_cond_bonf36"]) == (31, 60, True)
    assert tb["k2_excluding_thin_tuat"]["match"] == 20
    assert tb["k2_excluding_thin_tuat"]["survives_bonf36_5axes"] is True
    assert tb["k2_excluding_thin_tuat"]["survives_bonf36_4axes"] is False
    assert [s for s, ps in tb["per_star_klein4"].items() if ps["exact_klein4"]] == ["Liêm Trinh"]
    assert tb["luminaries_self_mirror"]["Thái Âm"]["best"]["k"] == 8
    assert tb["luminaries_self_mirror"]["Thái Âm"]["best"]["match"] == 5

    # 3. Trung Châu Tứ Mộ pair (Sửu–Mùi vs Thìn–Tuất) survives Bonferroni_90 in both orientations
    tc_top2 = d["books"]["trung_chau"]["axis_pairs_top6"][:2]
    assert all(x["pair"] == "Sửu–Mùi vs Thìn–Tuất" and x["survives_bonf90"] is True for x in tc_top2)
    assert tc_top2[0]["match"] == 13 and tc_top2[1]["match"] == 12

    # 4. Toàn Thư & Trung Châu do NOT show k=2 Z2×Z2
    assert d["books"]["toan_thu"]["k2_excluding_thin_tuat"]["survives_bonf36_5axes"] is False
    assert d["books"]["trung_chau"]["k2_excluding_thin_tuat"]["survives_bonf36_5axes"] is False

    # 5. Report text matches JSON key claims & runtime
    assert "46/66" in md and "61/72" in md and "44/72" in md
    assert "13/24" in md and "12/24" in md and "10/21" in md
    assert "Liêm Trinh" in md and "29,5 s" in md
    assert "p₄ = 0,00268" in md and "p₅ = 0,00058" in md
    assert "chưa qua `α₇₂`" in md
