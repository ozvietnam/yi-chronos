# -*- coding: utf-8 -*-
"""Kiểm thử tái lập Đợt 146 — Chuyên khảo 34 (TN75–TN76): giải mã nghịch lý Điều hầu."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_34 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-34.json"
_MD = _ROOT / "docs/nghien-cuu-bat-tu/34-GIAI-MA-NGHICH-LY-DIEU-HAU-VA-DINH-LY-XUNG-NGUYET-LENH.md"


def test_dot_34_reproducible_and_matches_committed_json() -> None:
    committed = json.loads(_JSON.read_text(encoding="utf-8"))
    fresh = run_all(write=False)
    assert fresh == committed
    assert committed["dot"] == 34
    assert committed["zero_pii"] is True
    assert committed["zero_llm"] is True
    assert committed["mc_perms"] == 20_000


def test_dot_34_paradox_mechanisms_and_honest_md() -> None:
    d = json.loads(_JSON.read_text(encoding="utf-8"))
    t75 = d["tn75_dieu_hau_paradox_decomposition"]
    t76 = d["tn76_structural_clash_theorem"]

    # Cơ chế 1: >= 80% lao dốc; dải 40-80% phẳng; bỏ >=80% & kiểm soát Lục Xung -> OR ~ 1, p > 0,5
    assert t75["by_phe_band_386"]["ge80"]["diff_pp"] < -50.0
    assert abs(t75["by_phe_band_386"]["40_80"]["diff_pp"]) < 2.0
    assert t75["cmh_dh_no_ge80_strat_xung"]["p_two_sided"] > 0.5
    assert t75["xung_rate_given_dh"]["dh_hit_pct"] > t75["xung_rate_given_dh"]["dh_miss_pct"]
    assert t75["xung_rate_given_dh"]["fisher_p"] < 0.01

    # Cơ chế 2: định lý 120 ô BANG_DIEU_HAU
    assert t76["n_cells_bang_dieu_hau"] == 120
    assert t76["primary_dh_month_clash_prob_pct"] > t76["random_element_month_clash_prob_pct"]
    assert t76["clash_prob_by_season_pct"]["hạ"] > 25.0
    assert t76["ttt_219_ge80_dh_fights_self"]["conflict"] == 30
    assert t76["svh_examples_dh_vs_phu_uc_conflict"]["n_examples"] == 40

    md = _MD.read_text(encoding="utf-8")
    for token in (
        "−24,20", "−20,72", "−59,30", "0,9726", "0,909033",
        "42,77%", "27,81%", "0,003644", "14,17%", "26,67%", "16,67%",
        "83,33%", "37,50%", "57,00%", "57,78%",
    ):
        assert token in md, token
    assert "*(Khi" not in md and "`|z|`" not in md
