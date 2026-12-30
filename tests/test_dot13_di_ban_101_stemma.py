# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 13: đối chiếu thực chứng 101 dị bản Toàn Thư với Đạo Tạng (1445 CE) & Toàn Thư Việt."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.tu_vi_lab.doi_chieu_101_di_ban import run_stemma_audit


def test_dot13_101_di_ban_stemma_matches_saved_snapshot():
    res = run_stemma_audit()
    assert res["total_variants"] == 101
    assert res["q1_variants"] == 28
    assert res["q2_variants"] == 73
    assert res["skipped_short_lt2_han"] == 1
    dt = res["dao_tang_1445"]
    assert dt["ban_in_khac_only"] == 10
    assert dt["ban_dang_dich_only"] == 0
    assert dt["both"] == 2
    assert dt["p_two_sided_binomial"] < 0.005
    pairs = {(w["q"], w["trang_in"], w["ban_dang_dich"], w["ban_in_khac"]) for w in dt["exclusive_witnesses"]}
    assert ("Q1", 45, "地动", "地劫") in pairs
    assert ("Q2", 68, "甲子辰", "申子辰") in pairs
    assert ("Q2", 90, "无机", "天机") in pairs
    tv = res["toan_thu_viet"]
    assert tv["ban_in_khac_only"] == 71
    assert tv["ban_dang_dich_only"] == 0
    assert res["json_leaks_count"] == 0

    snap_path = Path(__file__).resolve().parents[1] / "docs/nghien-cuu-tu-vi/so-lieu-dot-13-di-ban.json"
    snap = json.loads(snap_path.read_text(encoding="utf-8"))
    assert snap == res
