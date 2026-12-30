# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 13: kiểm hợp lệ từ vựng / bác lỗi OCR trên 101 dị bản Toàn Thư."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.tu_vi_lab.doi_chieu_101_di_ban import run_lexical_audit


def test_dot13_101_di_ban_lexical_audit_matches_snapshot():
    res = run_lexical_audit()
    assert res["method"] == "whole_corpus_lexical_check_not_locus_stemma"
    assert res["total_variants"] == 101
    assert res["q1_variants"] == 28
    assert res["q2_variants"] == 73
    assert res["skipped"] == {"short_lt2_han": 1, "same_han_after_strip": 4, "ellipsis": 2}
    assert res["evaluable_variants"] == 94

    dt = res["dao_tang_1445"]
    assert dt["ban_in_khac_only"] + dt["ban_dang_dich_only"] + dt["both"] + dt["neither"] == 94
    assert dt["ban_in_khac_only"] == 10
    assert dt["ban_dang_dich_only"] == 0
    assert dt["both"] == 2
    assert dt["neither"] == 82
    assert dt["p_two_sided_binomial_lexical"] < 0.005

    tv = res["toan_thu_viet"]
    assert tv["ban_in_khac_only"] + tv["ban_dang_dich_only"] + tv["both"] + tv["neither"] == 94
    assert tv["ban_in_khac_only"] == 71
    assert tv["ban_dang_dich_only"] == 0

    han_audit = res["toan_thu_q1_q2_han_audit"]
    assert han_audit["status"] == "CHUA_KIEM_BANG_CHU_HAN"
    assert han_audit["q1_json_han_chars"] == 0
    assert han_audit["q2_json_han_chars"] == 0

    snap_path = Path(__file__).resolve().parents[1] / "docs/nghien-cuu-tu-vi/so-lieu-dot-13-di-ban.json"
    assert json.loads(snap_path.read_text(encoding="utf-8")) == res
