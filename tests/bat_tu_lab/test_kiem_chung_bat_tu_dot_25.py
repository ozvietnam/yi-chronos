# -*- coding: utf-8 -*-
"""Kiểm thử tái lập tất định cho Chuyên khảo 25 (TN56–TN58) trên 386 lời bình Trích Thiên Tủy."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_25 import run_all

_ROOT = Path(__file__).resolve().parents[2]
_JSON_PATH = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-25.json"


def test_dot_25_saved_json_and_non_mutating_rerun() -> None:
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
    assert saved["bonferroni_m"] == 16
    assert saved["n_charts"] == 219
    assert saved["n_rows"] == 386
    assert saved["n_rows_with_van_branch"] == 353
    assert saved["n_rows_stem_only"] == 33
    assert saved["summary_significant_bonf_005"] == 1

    # TN56 — Tuần Không Vong (không lệch chọn mẫu, không dự báo vượt ngẫu nhiên)
    t56 = saved["tn56_khong_vong"]
    kv_any_bias = next(e for e in t56["selection_bias_219_vs_518400"] if e["feature"] == "kv_any_year_month_hour")
    assert kv_any_bias["count"] == 87
    assert kv_any_bias["sample_pct"] == 39.73
    assert all(not t["significant_bonf_005"] for t in t56["predictive_tests"].values())

    # TN57 — Xung–Hợp–Hại / Tam Hợp / Tam Hội / Thuần Dương–Âm
    t57 = saved["tn57_branch_stem_relations"]
    bias_map = {e["feature"]: e for e in t57["selection_bias_219_vs_518400"]}
    assert bias_map["tu_hinh"]["count"] == 49
    assert bias_map["thuan_cuc_combined"]["count"] == 44
    assert bias_map["tam_hoi_full3"]["count"] == 21

    xung_t = t57["predictive_tests"]["van_xung_natal"]
    assert xung_t["n_flag_1"] == 123
    assert xung_t["pct_flag_1"] == 40.65
    assert xung_t["pct_flag_0"] == 59.13
    assert xung_t["diff_pp"] == -18.48
    assert xung_t["significant_bonf_005"] is True
    assert xung_t["bonf_p"] < 0.05

    sens = t57["post_hoc_xung_sensitivity"]
    assert sens["n_van_1_xung"]["diff_pp"] == -29.14
    assert sens["n_van_1_no_chong_char"]["diff_pp"] == -27.43
    assert sens["within_chart_all"]["neg"] == 31
    assert sens["within_chart_all"]["pos"] == 9
    assert sens["within_chart_n_van_1"]["neg"] == 18
    assert sens["within_chart_n_van_1"]["pos"] == 3

    # TN58 — Vòng Trường Sinh 12 cung
    t58 = saved["tn58_truong_sinh_directions"]
    assert t58["all_branch_rows_canon"]["significant_bonf_005"] is False
    assert t58["all_branch_rows_all_fwd"]["significant_bonf_005"] is False
    assert t58["all_branch_rows_tang_can"]["significant_bonf_005"] is False
    assert t58["yin_rows_canon"]["pearson_r"] == 0.2134
    assert t58["yin_rows_all_fwd"]["pearson_r"] == 0.0893
    assert t58["yin_canon_vs_fwd_mcnemar_nonzero"]["discordant_n"] == 50
    assert t58["tho_hoa_vs_thuy_mcnemar_nonzero"]["discordant_n"] == 46
