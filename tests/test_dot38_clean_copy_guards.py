# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Đợt 38: làm sạch ngôn ngữ hướng người dùng trên 5 mô-đun
(`vuong_suy_dao_nghich`, `nu_menh`, `ban_hoi_tu_1_trang`, `khong_gio_sinh`, `health_synthesis`).
"""
from __future__ import annotations

from engine.bat_tu.khong_gio_sinh import danh_gia_khong_gio_sinh
from engine.bat_tu.nu_menh import analyze_nu_menh
from engine.bat_tu.vuong_suy_dao_nghich import detect_vuong_suy_paradox
from engine.cross_paradigm.ban_hoi_tu_1_trang import PARADIGM_GUARD
from engine.dong_y.health_synthesis import build_health_synthesis, render_synthesis_markdown


def test_vuong_suy_dao_nghich_clean_vietnamese() -> None:
    res = detect_vuong_suy_paradox("mộc", {"mộc": 8.0, "thủy": 1.0, "hỏa": 0.5, "thổ": 0.5, "kim": 0.0})
    assert res is not None
    nar = res["narrative"]
    for bad in ("Day Master", "heuristic", "Iron Rule"):
        assert bad not in nar, bad
    assert "Nhật chủ" in nar


def test_nu_menh_all_branches_clean_vietnamese() -> None:
    cases = [
        {"ngu_hanh": {"day_master_assessment": {"strength_tag": "weak"}}, "thap_than_distribution": {"visible": {"Thực Thần": 2, "Tỷ Kiên": 2, "Chính Tài": 2}}},
        {"ngu_hanh": {"day_master_assessment": {"strength_tag": "strong"}}, "thap_than_distribution": {"visible": {"Chính Quan": 1, "Thương Quan": 2, "Chính Ấn": 0}}},
        {"ngu_hanh": {"day_master_assessment": {"strength_tag": "weak"}}, "thap_than_distribution": {"visible": {"Chính Quan": 2.5, "Chính Ấn": 0}}},
        {"ngu_hanh": {"day_master_assessment": {"strength_tag": "strong"}}, "thap_than_distribution": {"visible": {"Chính Quan": 2, "Chính Ấn": 2}}},
    ]
    seen_types: set[str] = set()
    for state in cases:
        res = analyze_nu_menh(state, gender="nu")
        assert res is not None
        texts = [res["paradigm_guard"]]
        for p in res["patterns"]:
            seen_types.add(p["type"])
            texts.append(p.get("narrative", ""))
            texts.append(p.get("paradigm_warning", ""))
        for txt in texts:
            low = txt.lower()
            for bad in ("iron rule", "predict", "paradigm", "communication", "overbearing", "engine output"):
                assert bad not in low, (bad, txt)
    assert {"quan_sat_vo_can", "thuong_quan_khac_quan", "quan_qua_vuong_than_nhuoc", "thuc_thuong_ti_kiep_tai", "quan_an_can_bang"} <= seen_types


def test_nu_menh_removes_feudal_and_fertility_claims() -> None:
    cases = [
        {"ngu_hanh": {"day_master_assessment": {"strength_tag": "strong"}}, "thap_than_distribution": {"visible": {"Chính Ấn": 2.5}}},
        {"ngu_hanh": {"day_master_assessment": {"strength_tag": "strong"}}, "thap_than_distribution": {"visible": {"Chính Tài": 2, "Chính Ấn": 1, "Thực Thần": 1}}},
        {"ngu_hanh": {"day_master_assessment": {"strength_tag": "weak"}}, "thap_than_distribution": {"visible": {"Chính Ấn": 1.5}}},
        {"ngu_hanh": {"day_master_assessment": {"strength_tag": "weak"}}, "thap_than_distribution": {"visible": {"Thực Thần": 2.5, "Tỷ Kiên": 2, "Chính Tài": 2}}},
    ]
    banned = ("ÍT CON", "KHÓ CÓ CON", "CON CÁI ĐẦY ĐỦ", "dâm tà", "Quan = phu", "Khí phu áp đảo")
    seen_child = set()
    for state in cases:
        res = analyze_nu_menh(state, gender="nu")
        assert res is not None
        for p in res["patterns"]:
            if p["category"] == "co_con":
                seen_child.add(p["count_tag"])
            blob = f"{p.get('narrative', '')} {p.get('paradigm_warning', '')}"
            for bad in banned:
                assert bad not in blob, (p["type"], bad, blob)
    assert seen_child == {"it_con", "nhieu_con", "co_con", "kho_con"}


def test_ban_hoi_tu_and_khong_gio_sinh_guards_clean() -> None:
    assert "Iron Rule" not in PARADIGM_GUARD
    scan = danh_gia_khong_gio_sinh("1990-03-15", gender="nữ", timezone="Asia/Ho_Chi_Minh")
    guard = scan["paradigm_guard"]
    assert "Iron Rule" not in guard
    assert "predict" not in guard.lower()


def test_health_synthesis_headers_and_no_founder_leak() -> None:
    syn = build_health_synthesis("1985-03-14T09:30:00", "Asia/Ho_Chi_Minh", current_year=2026)
    md = render_synthesis_markdown(syn)
    for bad in ("Snapshot", "**Path:**", "Synthesis", "Tổng paradigm", "paradigm Anh", "paradigm", "Iron Rule", "Day Master"):
        assert bad not in md, bad
    assert "## 1. Tổng quan" in md
    assert "- **Hướng khí:**" in md
    assert "### Góc nhìn tổng hợp" in md
