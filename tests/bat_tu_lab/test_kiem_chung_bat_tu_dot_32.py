# -*- coding: utf-8 -*-
"""Kiểm thử tái lập Đợt 143 — Chuyên khảo 32 (TN71–TN72): thiên lệch độ dài & thứ tự lời bình."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_32 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-32.json"
_MD = _ROOT / "docs/nghien-cuu-bat-tu/32-THIEN-LECH-DO-DAI-GHI-CHEP-VA-THU-TU-LOI-BINH-386-DONG.md"


def test_dot_32_reproducible_and_matches_committed_json() -> None:
    committed = json.loads(_JSON.read_text(encoding="utf-8"))
    fresh = run_all(write=False)
    assert fresh == committed
    assert committed["dot"] == 32
    assert committed["zero_pii"] is True
    assert committed["zero_llm"] is True
    assert committed["mc_perms"] == 20_000


def test_dot_32_structural_biases_and_honest_md() -> None:
    d = json.loads(_JSON.read_text(encoding="utf-8"))
    t71 = d["tn71_truncation_and_length_bias"]
    t72 = d["tn72_element_and_order_sensitivity"]

    assert sum(v["n"] for v in t71["by_n_full"].values()) == 386
    assert sum(v["n"] for v in t71["by_n_moc"].values()) == 386
    assert sum(v["n"] for v in t71["by_token_kind"].values()) == 386

    # Thiên lệch cắt cụt và tử vong rõ rệt
    assert t71["by_n_full"]["2"]["fav_pct"] > t71["by_n_full"]["0"]["fav_pct"]
    assert t71["by_n_full"]["2"]["death_pct"] < t71["by_n_full"]["0"]["death_pct"]
    assert t71["trend_n_full_vs_fav"]["mc_p_two_sided"] < 0.005
    assert t71["trend_n_full_vs_death"]["spearman_r"] < 0
    assert t71["cmh_xung_353_strat_n_full"]["p_two_sided"] < 0.001
    assert t71["cmh_na_269_strat_n_full"]["p_two_sided"] < 0.02

    # Lục Xung phẳng về 0,00 điểm % ở nhóm n_full >= 2
    assert t71["xung_by_n_full"]["2"]["diff_pp"] == 0.0

    # Thiên lệch thứ tự lời bình trong lá & 5/5 lần bỏ hành đều giữ dấu âm
    eo = t72["entry_order_386"]
    assert eo["first_entry_per_chart"]["n"] + eo["later_entries_per_chart"]["n"] == 386
    assert eo["first_entry_per_chart"]["pct"] > eo["later_entries_per_chart"]["pct"]
    assert eo["fisher_p"] < 0.001
    assert all(v["diff_pp"] < 0 for v in t72["leave_one_year_element_out_199"].values())

    md = _MD.read_text(encoding="utf-8")
    for token in (
        "43,59%", "33,33%", "73,13%", "2,99%", "74,29%", "0,000034",
        "16,3657", "0,000052", "6,8858", "0,008688",
        "59,82%", "41,32%", "0,000330", "−52,58", "−24,70", "0,303825",
    ):
        assert token in md, token
    assert "*(Khi" not in md and "`|z|`" not in md
