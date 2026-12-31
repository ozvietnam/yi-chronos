# -*- coding: utf-8 -*-
"""Kiểm thử tái lập tất định cho Chuyên khảo 26 (TN59–TN60): cơ chế Lục Xung & kiểm chứng ngoài mẫu."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_26 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON_PATH = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-26.json"


def test_dot_26_saved_json_and_non_mutating_rerun() -> None:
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

    s59 = saved["tn59_single_decade_rows"]
    assert s59["n_rows"] == 283
    assert s59["cmh_stratified_by_band"]["cmh_p_two_sided"] < 1e-5
    assert s59["by_strength_band"]["ge80"]["fav_1"] == 0
    assert s59["by_strength_band"]["ge80"]["n_1"] == 12
    assert s59["phu_uc_ky_vs_dung"]["diff_pp"] == -1.02
    assert all(v["pct"] < 37.0 for v in s59["six_clash_pairs"].values())

    s60 = saved["tn60_single_decade_rows"]
    assert s60["rule_accuracy"]["no_xung_only"]["pct"] == 61.48
    assert s60["rule_accuracy"]["phu_uc_50"]["pct"] == 49.82
    assert s60["mcnemar_no_xung_vs_phu_uc"]["mcnemar_p_two_sided"] < 0.01
    assert s60["group_kfold_5_logistic"]["xung_only"]["auroc"] > 0.55
    assert s60["group_kfold_5_logistic"]["phu_uc_only"]["auroc"] < 0.51
    assert s60["in_sample_xung_auroc"] == 0.6252
