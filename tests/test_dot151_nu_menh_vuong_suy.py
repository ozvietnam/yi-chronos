# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Đợt 151:
1. `nu_menh.py`: sửa lỗi khóa `"Tỉ Kiên"` → `"Tỷ Kiên"` (trước đó bỏ rơi 100% lượt `"Tỷ Kiên"`,
   làm mất 36.111/50.009 = 72,21% ca `phong_luu` trên 518.400 bộ hợp lệ) và ghim nền `34,34%`
   cho `quan_an_can_bang`.
2. `vuong_suy_dao_nghich.py`: đồng bộ nhãn hiển thị `state_vi` khớp đúng ngưỡng mã thực thi
   (`phe mình ≥65%/≥80% & DM ≥35%`, `≤18%`, `≤10%`).
"""
from __future__ import annotations

from engine.bat_tu.nu_menh import analyze_nu_menh
from engine.bat_tu.vuong_suy_dao_nghich import detect_vuong_suy_paradox


def test_nu_menh_counts_ty_kien_and_labels_base_rate() -> None:
    state = {
        "thap_than_distribution": {
            "visible": {"Thực Thần": 2, "Tỷ Kiên": 2, "Chính Tài": 2},
            "hidden": {"Chính Quan": 2, "Chính Ấn": 2},
        },
        "ngu_hanh": {"day_master_assessment": {"strength_tag": "strong"}},
    }
    res = analyze_nu_menh(state, gender="nu")
    assert res is not None
    assert res["counts"]["ti_kiep"] == 2.0
    types = {p["type"]: p["narrative"] for p in res["patterns"]}
    assert "thuc_thuong_ti_kiep_tai" in types
    assert "quan_an_can_bang" in types
    assert "34,34%" in types["quan_an_can_bang"]
    assert "518.400" in types["quan_an_can_bang"]


def test_vuong_suy_labels_match_real_code_thresholds() -> None:
    tv = detect_vuong_suy_paradox("mộc", {"mộc": 4.0, "thủy": 3.0, "hỏa": 1.0, "thổ": 1.0, "kim": 1.0})
    assert tv is not None and tv["state"] == "thai_vuong"
    assert "≥65%" in tv["state_vi"] and "≥35%" in tv["state_vi"]

    cv = detect_vuong_suy_paradox("mộc", {"mộc": 5.0, "thủy": 3.5, "hỏa": 0.5, "thổ": 0.5, "kim": 0.5})
    assert cv is not None and cv["state"] == "cuc_vuong"
    assert "≥80%" in cv["state_vi"] and "≥35%" in cv["state_vi"]

    ts = detect_vuong_suy_paradox("mộc", {"mộc": 1.0, "thủy": 0.5, "hỏa": 3.5, "thổ": 3.0, "kim": 2.0})
    assert ts is not None and ts["state"] == "thai_suy"
    assert "≤18%" in ts["state_vi"]

    cs = detect_vuong_suy_paradox("mộc", {"mộc": 0.5, "thủy": 0.0, "hỏa": 3.5, "thổ": 3.5, "kim": 2.5})
    assert cs is not None and cs["state"] == "cuc_suy"
    assert "≤10%" in cs["state_vi"]
