# -*- coding: utf-8 -*-
"""Kiểm thử tái lập tất định cho Chuyên khảo 28 (TN63–TN64): 8 sao Thần Sát & Thông Căn."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_28 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON_PATH = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-28.json"


def test_dot_28_saved_json_and_non_mutating_rerun() -> None:
    assert _JSON_PATH.is_file(), _JSON_PATH
    raw_before = _JSON_PATH.read_bytes()
    mtime_before = _JSON_PATH.stat().st_mtime_ns

    saved = json.loads(raw_before.decode("utf-8"))
    recomputed = run_all(write=False)

    assert _JSON_PATH.read_bytes() == raw_before
    assert _JSON_PATH.stat().st_mtime_ns == mtime_before
    assert recomputed == saved

    assert saved["zero_pii"] is True
    assert saved["zero_llm"] is True
    assert saved["mc_perms"] == 20_000

    t63 = saved["tn63_than_sat_8_stars"]
    assert t63["bonferroni_m"] == 8
    assert t63["sig_bonf_005"] == 1
    assert t63["stars_8"]["kiep_sat"]["significant_bonf_005"] is True
    assert t63["stars_8"]["kiep_sat"]["diff_pp"] == 14.53
    assert t63["stars_8"]["thien_at"]["bonf_p"] == 1.0
    assert t63["mean_cat_stars_fav_vs_unfav"]["fav_mean"] > 0.0
    assert t63["mean_hung_stars_fav_vs_unfav"]["fav_mean"] > 0.0

    p64 = saved["tn64_thong_can"]["exact_518400_base_rate"]
    assert p64["has_any_root"]["pct"] == 68.36
    assert p64["vo_can_no_root"]["pct"] == 31.64
    assert p64["has_all_3_roots"]["charts"] == 6300
    assert p64["by_day_master"]["Giáp"]["has_loc_pct"] == 35.81
    assert p64["by_day_master"]["Bính"]["has_loc_pct"] == 22.97

    t64 = saved["tn64_thong_can"]["ttt_empirical_tests"]
    assert t64["single_decade_xung_hits_root_vs_other"]["diff_pp"] == 0.0
    assert t64["natal_has_any_root"]["significant_bonf_005"] is False
