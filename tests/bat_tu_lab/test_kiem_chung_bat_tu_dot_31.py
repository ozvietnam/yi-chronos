# -*- coding: utf-8 -*-
"""Kiểm thử tái lập Đợt 142 — Chuyên khảo 31 (TN69–TN70): kiểm định cụm lá Nạp Âm Năm–Đại Vận."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_31 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-31.json"
_MD = _ROOT / "docs/nghien-cuu-bat-tu/31-KIEM-DINH-CUM-LA-NAP-AM-NAM-DAI-VAN-VA-LUC-XUNG.md"


def test_dot_31_reproducible_and_matches_committed_json() -> None:
    committed = json.loads(_JSON.read_text(encoding="utf-8"))
    fresh = run_all(write=False)
    assert fresh == committed
    assert committed["dot"] == 31
    assert committed["zero_pii"] is True
    assert committed["zero_llm"] is True
    assert committed["mc_perms"] == 20_000
    assert committed["boot_b"] == 10_000


def test_dot_31_cluster_robust_invariants_and_honest_md() -> None:
    d = json.loads(_JSON.read_text(encoding="utf-8"))
    t69 = d["tn69_cluster_robust_nap_am"]
    t70 = d["tn70_group_kfold_comparison"]

    # Hai tập tiền định chưa vượt Bonferroni 0,05 ở hoán vị cấp lá
    assert t69["chart_perm_all_269"]["significant_bonf_005"] is False
    assert t69["chart_perm_single_199"]["significant_bonf_005"] is False
    assert t69["chart_perm_no_xung_144"]["significant_bonf_005"] is True

    # Nội lá sụp về cân bằng tuyệt đối 17 vs 17
    ps = t69["paired_sign_na_all_269"]
    assert (ps["n_mixed_charts"], ps["win_no_khac"], ps["win_khac"], ps["ties"]) == (42, 17, 17, 8)
    assert ps["sign_p_two_sided"] == 1.0

    # CMH và 5 hướng sinh khắc
    assert t69["cmh_na_stratified_by_xung_199"]["p_two_sided"] < 0.02
    dirs = t69["direction_5way_single_199"]
    assert sum(v["n"] for v in dirs.values()) == 199
    assert dirs["nam_khac_van"]["pct"] < dirs["ty_hoa"]["pct"]
    assert dirs["van_khac_nam"]["pct"] < dirs["ty_hoa"]["pct"]

    # 2x2 interaction sums cleanly to 199
    inter = t70["interaction_2x2_single_199"]
    assert sum(v["n"] for v in inter.values()) == 199
    assert t70["single_199"]["xung_plus_na"]["auroc"] > t70["single_199"]["xung_only"]["auroc"]

    md = _MD.read_text(encoding="utf-8")
    for token in ("0,090895", "0,084146", "0,019199", "6,5411", "0,010541", "36,11%", "38,89%", "0,5722", "62,81%"):
        assert token in md, token
    assert "*(Khi" not in md and "`|z|`" not in md
