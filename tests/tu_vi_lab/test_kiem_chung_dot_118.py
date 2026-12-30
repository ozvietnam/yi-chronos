"""Kiểm thử hồi quy Đợt 118 — Chuyên khảo 55: phả hệ D12 trên 5 bảng chính tinh & 46 ô phụ tinh."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-118.json"
MD_PATH = ROOT / "docs/nghien-cuu-tu-vi/55-PHA-HE-D12-5-BANG-CHINH-TINH-VA-46-O-PHU-TINH.md"


def test_dot118_five_tables_lineage_split_and_aux_180() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    md = MD_PATH.read_text(encoding="utf-8")
    t5 = d["five_tables"]

    assert d["meta"]["n_perm"] == 50_000
    assert d["meta"]["seed"] == 118
    assert set(t5.keys()) == {"TT_Q2", "TT_Q3", "TC", "TB", "LGCT"}

    # 1. All 5 tables survive exact 180° (α5 = 0.01)
    for k, row in t5.items():
        assert row["exact_180"]["survives_bonf5"] is True, k

    # 2. Chinese lineage (TT_Q2, TT_Q3, TC): no k=2; Tứ Mộ dominates (TC survives α150; TT_Q3 misses α6)
    for k in ("TT_Q2", "TT_Q3", "TC"):
        assert t5[k]["k2_suu_mui"]["survives_bonf60_rate"] is False
    assert t5["TC"]["tu_mo_pair"]["same"]["survives_bonf150_rate"] is True
    assert t5["TC"]["tu_mo_pair"]["flip"]["survives_bonf150_rate"] is True
    assert t5["TT_Q2"]["tu_mo_pair"]["same"]["total"] == 21
    assert t5["TT_Q3"]["tu_mo_pair"]["same"]["total"] == 15
    assert t5["TT_Q3"]["tu_mo_pair"]["same"]["survives_repl6_rate"] is False
    assert t5["TT_Q3"]["tu_mo_pair"]["flip"]["survives_repl6_rate"] is False
    assert "survives_repl6_rate" not in t5["TT_Q2"]["tu_mo_pair"]["same"]

    # 3. Tân Biên lineage (TB, LGCT): k=2 survives α60 (and LGCT survives α6); no Tứ Mộ
    for k in ("TB", "LGCT"):
        assert t5[k]["k2_suu_mui"]["survives_bonf60_rate"] is True
        assert t5[k]["liem_trinh_k2"] == "5/5"
    assert t5["LGCT"]["k2_suu_mui"]["survives_repl6_rate"] is True
    assert t5["LGCT"]["tu_mo_pair"]["same"]["survives_repl6_rate"] is False
    assert t5["LGCT"]["tu_mo_pair"]["flip"]["survives_repl6_rate"] is False
    assert t5["LGCT"]["k8_thin_tuat"]["survives_bonf60_rate"] is False
    assert t5["LGCT"]["k2_excl_thin_tuat"]["survives_bonf60_rate"] is False

    # 4. 11 auxiliary stars (46 cells): 8/11 (36/46 = 78.26%) 180°-symmetric
    aux = d["aux_tan_bien_46"]
    assert (aux["n_aux_stars"], aux["total_cells"]) == (11, 46)
    assert (aux["sym_180_stars"], aux["sym_180_cells"]) == (8, 36)
    assert aux["sym_180_cell_pct"] == 78.26

    # 5. Report text matches JSON key numbers (no fragile hardcoded wall-clock assertion)
    for tok in (
        "α₆ = 0,05 / 6 = 0,008333", "46/66", "40/52", "44/72", "61/72", "55/66",
        "10/21", "8/15", "12/24", "13/24", "6/24", "4/22",
        "32/60", "29/55", "36/46", "78,26%", "0,00096", "0,0016", "CHƯA vượt `α₆",
    ):
        assert tok in md, f"Thiếu số liệu: {tok}"
