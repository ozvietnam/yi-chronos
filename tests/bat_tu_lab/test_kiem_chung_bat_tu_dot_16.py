# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Chuyên khảo 16 (TN38–TN39) — Trạch Nhật Hiệp Kỷ 151 năm (55.152 ngày)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_16 import run_tn38_tn39_trach_nhat_151y

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-16.json"
_DOC = _ROOT / "docs/nghien-cuu-bat-tu/16-TY-LE-NEN-TRACH-NHAT-151-NAM-VA-3-KIEM-DINH-DOC-LAP.md"


def test_dot16_json_reproducible_and_independence() -> None:
    saved = json.loads(_JSON.read_text(encoding="utf-8"))
    assert saved["zero_pii"] is True
    assert saved["zero_llm"] is True

    tn38, tn39 = run_tn38_tn39_trach_nhat_151y()
    assert tn38 == saved["tn38_base_rates_151y"]
    assert tn39 == saved["tn39_independence_tests"]

    assert tn38["n_days"] == 55152
    assert sum(tn38["truc_counts"].values()) == 55152
    assert sum(tn38["tu_loai_counts"].values()) == 55152
    assert sum(tn38["summary_label_counts"].values()) == 55152
    assert sum(tn39["hoang_dao_vs_flagged_ky"]["table_hac_clean_hac_flag_hd_clean_hd_flag"]) == 55152
    assert sum(tn39["hoang_dao_vs_28tu_cat"]["table_hac_noncat_hac_cat_hd_noncat_hd_cat"]) == 55152
    assert tn39["hoang_dao_vs_flagged_ky"]["chi2_df1"] < 0.05
    assert tn39["hoang_dao_vs_28tu_cat"]["chi2_df1"] < 0.05
    assert tn39["hoang_dao_vs_12_truc"]["chi2_df11"] < 1.0
    cmp27 = tn38["compare_2027_vs_151y"]
    assert abs(cmp27["hoang_dao_z"]) < 0.5
    assert abs(cmp27["flagged_z"]) < 0.5
    assert abs(cmp27["clean_hd_z"]) < 0.5


def test_dot16_doc_matches_json_sha_and_key_figures() -> None:
    doc = _DOC.read_text(encoding="utf-8")
    sha = hashlib.sha256(_JSON.read_bytes()).hexdigest()
    assert sha in doc
    for token in (
        "55.152",
        "50,01%",
        "38,06%",
        "30,98%",
        "24,11%",
        "-0,1744",
        "12,60%",
        "+0,211",
        "-0,191",
        "-0,306",
        "0,004",
        "0,000",
        "0,21",
        "38,05%",
        "38,08%",
    ):
        assert token in doc, token
