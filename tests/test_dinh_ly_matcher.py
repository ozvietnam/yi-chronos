# -*- coding: utf-8 -*-
"""Kiểm bộ khớp tất định 63 Định Lý Gốc Trung Đạo (0-LLM, Zero-PII)."""
from __future__ import annotations

from engine.cross_paradigm.plain_tiers import attach_plain_tiers
from engine.tinh_hoa.dinh_ly_matcher import chon_dinh_ly_van_hanh


def test_empty_input_returns_2_to_3_diverse_theorems() -> None:
    res = chon_dinh_ly_van_hanh({}, {})
    assert 2 <= len(res) <= 3
    ids = [r["id"] for r in res]
    mons = [r["mon"] for r in res]
    assert len(ids) == len(set(ids))
    assert len(mons) == len(set(mons))
    for item in res:
        assert item.get("ten") and item.get("ly_do_khop")
        assert item.get("tuong_thien_nhien")
        assert "birth" not in item and "email" not in item


def test_matches_vo_chinh_dieu_and_bat_tu_extreme() -> None:
    res = chon_dinh_ly_van_hanh(
        {
            "tu_vi": {"menh_stars": [], "sat_count_at_menh": 0},
            "bat_tu": {"adr0042_extreme": True, "direction": "tiet_giam"},
            "ky_mon": {"cach_cuc_count": 2},
        },
        {"axes_active": ["t_birth", "t_query"], "concordance_tied": False},
    )
    ids = [r["id"] for r in res]
    assert "vo_chinh_dieu" in ids
    assert "bat_tu_thap_than_can_bang" in ids
    assert "ky_mon_mon_cua_sang" in ids
    assert len(ids) == 3


def test_matches_sat_pha_and_bat_tu_weak_and_tied_concordance() -> None:
    res = chon_dinh_ly_van_hanh(
        {
            "tu_vi": {"menh_stars": ["Thất Sát"], "sat_count_at_menh": 2},
            "bat_tu": {"adr0042_weak_zone": True, "direction": "boi_duong"},
            "ha_lac": {"menh_hop_cach": "khong_hop_cach"},
        },
        {"concordance_tied": True},
    )
    ids = [r["id"] for r in res]
    assert "tu_phu_sat_pha" in ids
    assert "bat_tu_dung_than" in ids
    assert "lien_mon_hoi_tu_da_chieu" in ids


def test_attach_plain_tiers_populates_dinh_ly_van_hanh_without_pii() -> None:
    out = attach_plain_tiers({
        "birth_datetime_local": "1990-05-15T10:30",
        "overview": {"dominant_tempo_vi": "hợp tiết giảm", "concordance_tied": True},
        "school_details": {
            "tu_vi": {"menh_stars": ["Cự Môn"], "sat_count_at_menh": 0},
            "bat_tu": {"adr0042_extreme": True, "direction": "tiet_giam"},
        },
    })
    dls = out.get("dinh_ly_van_hanh")
    assert isinstance(dls, list) and 2 <= len(dls) <= 3
    joined = str(dls)
    assert "1990-05-15" not in joined
    assert "bat_tu_thap_than_can_bang" in [d["id"] for d in dls]
