# -*- coding: utf-8 -*-
"""Kiểm thử tái lập Đợt 147 — Chuyên khảo 35 (TN77–TN78): CTBG gốc, định lý 518.400 bộ & GroupKFold."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_35 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-35.json"
_MD = _ROOT / "docs/nghien-cuu-bat-tu/35-DOI-SANH-CUNG-THONG-BAO-GIAM-VA-DINH-LY-518400-BO.md"


def test_dot_35_reproducible_and_matches_committed_json() -> None:
    committed = json.loads(_JSON.read_text(encoding="utf-8"))
    fresh = run_all(write=False)
    assert fresh == committed
    assert committed["dot"] == 35
    assert committed["zero_pii"] is True
    assert committed["zero_llm"] is True


def test_dot_35_ctbg_518400_and_group_kfold_invariants() -> None:
    d = json.loads(_JSON.read_text(encoding="utf-8"))
    t77 = d["tn77_ctbg_vs_bang_and_518400"]
    t78 = d["tn78_group_kfold_arena"]

    assert t77["n_cells_bang_dieu_hau"] == 120
    assert t77["n_cells_ctbg"] == 101
    assert t77["n_missing_in_ctbg"] == 19
    assert t77["same_first_stem"] == 56
    assert t77["overlap_any_stem"] == 99

    # Định lý 518.400 bộ chính xác
    c5 = t77["exact_518400_four_pillar_clash"]
    assert c5["total_charts"] == 518_400
    assert c5["dh_primary_any_pillar_clash_pct"] > c5["random_branch_any_pillar_clash_pct"]
    assert c5["by_season"]["hạ"]["dh_pct"] > 43.0
    assert c5["by_season"]["đông"]["dh_pct"] > 35.0

    # CTBG gốc tái lập đúng nghịch lý ge80 vs 40-80%
    assert abs(t77["ctbg_on_ttt"]["band_40_80"]["diff_pp"]) < 3.0
    assert t77["ctbg_on_ttt"]["band_ge80"]["diff_pp"] < -40.0

    # GroupKFold 202 câu đầu: AUROC khiêm tốn < 0.60
    assert t78["first_202_clean_cluster"]["no_xung_plus_dh_any"]["auroc"] < 0.60
    assert t78["first_202_clean_cluster"]["no_xung_plus_tong80_exploratory"]["auroc"] > 0.50

    md = _MD.read_text(encoding="utf-8")
    for token in (
        "55,45%", "98,02%", "44,39%", "60,81%", "−41,82",
        "33,89%", "29,39%", "43,51%", "35,81%", "+14,12",
        "0,5767", "65,84%", "61,39%", "0,5506",
    ):
        assert token in md, token
    assert "*(Khi" not in md and "`|z|`" not in md
