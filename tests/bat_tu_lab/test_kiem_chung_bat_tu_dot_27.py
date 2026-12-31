# -*- coding: utf-8 -*-
"""Kiểm thử tái lập tất định cho Chuyên khảo 27 (TN61–TN62): TKĐX, Phục Ngâm & Thái Tuế 2027."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_27 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON_PATH = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-27.json"


def test_dot_27_saved_json_and_non_mutating_rerun() -> None:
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
    assert saved["bonferroni_m"] == 5

    # TN61 — 0/5 qua Bonferroni; đồng nhất cực tính TKĐX trên vòng 60 Hoa Giáp
    t61_all = saved["tn61_ttt_pillar_interactions"]["all_branch_rows"]
    t61_one = saved["tn61_ttt_pillar_interactions"]["single_decade_rows"]
    assert all(not v["significant_bonf_005"] for v in t61_all["primary_tests_bonf_m5"].values())
    assert all(not v["significant_bonf_005"] for v in t61_one["primary_tests_bonf_m5"].values())
    assert t61_all["tkdx_vs_branch_only_clash_strict"] == t61_all["tkdx_vs_branch_only_clash_broad"]
    assert t61_one["tkdx_vs_branch_only_clash_strict"] == t61_one["tkdx_vs_branch_only_clash_broad"]

    # TN62 — Tỷ lệ nền chính xác năm Đinh Mùi 2027 trên 518.400 bộ
    dm = saved["tn62_dinh_mui_2027_base_rates"]["dinh_mui_2027"]
    a4 = dm["any_of_4_pillars_518400"]
    assert dm["target"] == "Đinh Mùi"
    assert dm["year_pillar_only_pct"]["thai_tue_union"] == 33.33
    assert a4["phuc_ngam"]["pct"] == 6.29
    assert a4["tkdx_strict"]["pct"] == 12.63
    assert a4["tkdx_strict"] == a4["tkdx_broad"]
    assert a4["truc"]["pct"] == 29.39
    assert a4["xung"]["pct"] == 29.39
    assert a4["hai"]["pct"] == 29.39
    assert a4["xung_or_hai"]["pct"] == 51.77
    assert a4["thai_tue_any4"]["pct"] == 80.25
    assert saved["tn62_dinh_mui_2027_base_rates"]["invariance_60_hoa_giap"]["thai_tue_any4_pct_unique"] == [
        68.36, 80.25, 88.42,
    ]
