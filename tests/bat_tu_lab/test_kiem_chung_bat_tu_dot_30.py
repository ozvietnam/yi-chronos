# -*- coding: utf-8 -*-
"""Kiểm thử tái lập tất định cho Chuyên khảo 30 (TN67–TN68): 36/36 sao Thần Sát & Nạp Âm."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_30 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON_PATH = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-30.json"


def test_dot_30_saved_json_and_non_mutating_rerun() -> None:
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

    # TN67 — 36/36 sao phi giới tính: 0/36 qua Bonferroni
    t67 = saved["tn67_all_36_than_sat"]
    assert len(t67["all_36_stars"]) == 36
    assert t67["bonferroni_m"] == 36
    assert t67["n_sig_bonf_005"] == 0
    assert t67["n_sig_raw_005"] == 2
    assert t67["n_zero_chart_stars"] == 1
    assert t67["kiep_sat_at_m36"]["bonf_p"] > 0.15

    # TN68 — Nạp Âm: tỷ lệ nền 20/40/40, trực giao 100% với Lục Xung, kiểm định Năm-Ngày vô hiệu
    t68 = saved["tn68_nap_am"]
    yvd = t68["exact_518400_base_rate"]["year_vs_day_relation"]
    assert yvd["ty_hoa"]["pct"] == 20.0
    assert yvd["tuong_sinh"]["pct"] == 40.0
    assert yvd["tuong_khac"]["pct"] == 40.0
    assert t68["ttt_empirical_tests"]["natal_year_vs_day_khac"]["significant_bonf_005"] is False

    ph = t68["post_hoc_xung_orthogonality"]
    assert ph["orthogonality_60x60_given_xung"]["pct"] == 40.0
    assert ph["orthogonality_60x60_non_xung"]["pct"] == 40.0
    assert ph["no_xung_na_year"]["diff_pp"] == -24.74
