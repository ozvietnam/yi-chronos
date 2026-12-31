# -*- coding: utf-8 -*-
"""Kiểm thử tái lập Đợt 144 — Chuyên khảo 33 (TN73–TN74): đấu trường 4 quy tắc sạch cụm & thứ tự tiểu sử."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_33 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-33.json"
_MD = _ROOT / "docs/nghien-cuu-bat-tu/33-DAU-TRUONG-4-QUY-TAC-SACH-CUM-VA-THU-TU-TIEU-SU.md"


def test_dot_33_reproducible_and_matches_committed_json() -> None:
    committed = json.loads(_JSON.read_text(encoding="utf-8"))
    fresh = run_all(write=False)
    assert fresh == committed
    assert committed["dot"] == 33
    assert committed["zero_pii"] is True
    assert committed["zero_llm"] is True


def test_dot_33_arena_and_biography_order_invariants() -> None:
    d = json.loads(_JSON.read_text(encoding="utf-8"))
    t73 = d["tn73_four_rule_arena"]
    t74 = d["tn74_entry_order_biography_check"]

    assert t73["all_386"]["phu_uc"]["acc_pct"] == 52.07
    assert t73["first_202_branch_clean_cluster"]["no_xung"]["acc_pct"] == 62.38
    assert t73["branch_n_full_0_84"]["mcnemar_no_xung_vs_phu_uc"]["p_two_sided"] < 0.02

    # Điều hầu tra thô dưới 50% ở cả 7/7 lát cắt
    for k in (
        "all_386", "branch_353", "first_219_clean_cluster",
        "first_202_branch_clean_cluster", "branch_n_full_0_84",
        "branch_n_full_1_199", "branch_n_full_ge2_70",
    ):
        assert t73[k]["dieu_hau_primary"]["acc_pct"] < 50.0, k
        assert t73[k]["dieu_hau_any"]["acc_pct"] < 50.0, k

    # Thứ tự tiểu sử: từ mất mát tăng dần 0 -> 1 -> 2+
    be = t74["by_entry_idx"]
    assert be["0"]["n"] + be["1"]["n"] + be["2+"]["n"] == 386
    assert be["0"]["death_pct"] < be["1"]["death_pct"] < be["2+"]["death_pct"]
    assert t74["entry_0_vs_ge1_death_fisher_p"] < 0.0001

    md = _MD.read_text(encoding="utf-8")
    for token in (
        "52,07%", "59,21%", "62,38%", "73,81%", "0,013718",
        "42,49%", "41,10%", "40,59%", "0,152714", "0,481498",
        "15,98%", "32,74%", "42,59%", "0,000009",
    ):
        assert token in md, token
    assert "*(Khi" not in md and "`|z|`" not in md
