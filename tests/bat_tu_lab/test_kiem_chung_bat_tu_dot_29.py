# -*- coding: utf-8 -*-
"""Kiểm thử tái lập tất định cho Chuyên khảo 29 (TN65–TN66): kiểm toán 249 luật Sổ Đời Sống."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_29 import _exact_days_29_31, run_sample

_ROOT = Path(__file__).resolve().parents[2]
_JSON_PATH = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-29.json"


def test_dot_29_saved_json_and_spot_determinism() -> None:
    assert _JSON_PATH.is_file(), _JSON_PATH
    raw_before = _JSON_PATH.read_bytes()
    mtime_before = _JSON_PATH.stat().st_mtime_ns
    saved = json.loads(raw_before.decode("utf-8"))

    # Xác nhận bộ tính ngày 29–31 khớp tuyệt đối và hàm lấy mẫu tất định (không ghi đĩa)
    cal = _exact_days_29_31()
    assert cal == saved["tn66_days_29_31_omission_bias"]["calendar_days_1930_2020"]
    assert cal["omitted_pct"] == 8.01

    s1 = run_sample(n_cal=120, seed=20261231)
    s2 = run_sample(n_cal=120, seed=20261231)
    assert s1 == s2
    assert _JSON_PATH.read_bytes() == raw_before
    assert _JSON_PATH.stat().st_mtime_ns == mtime_before

    assert saved["zero_pii"] is True
    assert saved["zero_llm"] is True
    assert saved["n_cal"] == 10_000
    assert saved["n_rules_total"] == 249
    assert saved["n_grouped_ve_rules"] == 5
    assert saved["n_non_ve_rules"] == 244

    t65 = saved["tn65_calibration_audit"]
    assert t65["n_diff_ge_1_5_pp"] == 13
    assert t65["n_diff_ge_2_0_pp"] == 5
    assert t65["n_abs_z_ge_3"] == 2
    assert t65["max_abs_diff_pp"] == 2.47
    assert len(t65["exact_duplicate_groups_nam"]) == 29
    assert t65["gender_diffs_on_shared_rules"] == []
    assert sum(t65["barnum_buckets_non_ve"].values()) == 244
    assert t65["barnum_buckets_non_ve"]["ge_50"] == 1
    assert t65["barnum_buckets_non_ve"]["30_to_49_9"] == 18

    t66 = saved["tn66_days_29_31_omission_bias"]
    assert t66["n_bonf_significant"] == 0
    assert t66["n_raw_p_lt_005"] == 20
