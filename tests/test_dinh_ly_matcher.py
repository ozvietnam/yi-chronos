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
            "bat_tu": {"adr0042_extreme": True, "direction": "can_tiet_giam"},
        },
    })
    dls = out.get("dinh_ly_van_hanh")
    assert isinstance(dls, list) and 2 <= len(dls) <= 3
    joined = str(dls)
    assert "1990-05-15" not in joined
    assert "bat_tu_thap_than_can_bang" in [d["id"] for d in dls]


def test_no_false_khong_kiep_and_matches_real_trang_hoi_tu_directions() -> None:
    # Regression P1 #1: ", không có Lục Sát" in summary_vi must NOT trigger khong_kiep
    res_no_sat = chon_dinh_ly_van_hanh(
        {
            "tu_vi": {
                "menh_stars": ["Thiên Phủ"],
                "sat_at_menh": [],
                "sat_count_at_menh": 0,
                "summary_vi": "Mệnh (Dần) tọa Thiên Phủ, Thủy Nhị Cục, không có Lục Sát",
            },
            "bat_tu": {"adr0042_extreme": False, "direction": "can_tiet_giam"},
            "ha_lac": {"menh_hop_cach": "trung_binh"},
        },
        {},
    )
    ids_no_sat = [r["id"] for r in res_no_sat]
    assert "khong_kiep" not in ids_no_sat
    assert "bat_tu_thap_than_can_bang" in ids_no_sat

    # Real sat_at_menh containing Địa Không MUST match khong_kiep
    res_with_kk = chon_dinh_ly_van_hanh(
        {"tu_vi": {"menh_stars": ["Thiên Phủ"], "sat_at_menh": ["Địa Không"], "sat_count_at_menh": 1}},
        {},
    )
    assert "khong_kiep" in [r["id"] for r in res_with_kk]

    # Thái Âm matches co_nguyet_dong_luong & can_boi_duong matches bat_tu_dung_than
    res_thai_am = chon_dinh_ly_van_hanh(
        {
            "tu_vi": {"menh_stars": ["Thái Âm"], "sat_at_menh": [], "sat_count_at_menh": 0},
            "bat_tu": {"adr0042_weak_zone": False, "direction": "can_boi_duong"},
        },
        {},
    )
    ids_ta = [r["id"] for r in res_thai_am]
    assert "co_nguyet_dong_luong" in ids_ta
    assert "bat_tu_dung_than" in ids_ta


def test_edge_cases_bool_personal_year_and_invalid_limits() -> None:
    res_bool = chon_dinh_ly_van_hanh({"than_so": {"personal_year": {"value": True}}}, {})
    assert "than_so_chu_ky_chin_nam" not in [r["id"] for r in res_bool]
    res_bool_raw = chon_dinh_ly_van_hanh({"than_so": {"personal_year": True}}, {})
    assert "than_so_chu_ky_chin_nam" not in [r["id"] for r in res_bool_raw]

    assert chon_dinh_ly_van_hanh({}, {}, limit=0) == []
    assert chon_dinh_ly_van_hanh({}, {}, limit=False) == []
    assert len(chon_dinh_ly_van_hanh({}, {}, limit=None)) == 3  # type: ignore[arg-type]
    assert len(chon_dinh_ly_van_hanh({}, {}, limit=float("nan"))) == 3  # type: ignore[arg-type]
    assert len(chon_dinh_ly_van_hanh({}, {}, limit=float("inf"))) == 3  # type: ignore[arg-type]
    assert len(chon_dinh_ly_van_hanh({}, {}, limit="abc")) == 3  # type: ignore[arg-type]
