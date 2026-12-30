# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 1 Đón Tết: Lưu Niên & Vận 12 Tháng Âm Lịch (trích nguồn, tháng nhuận, chống Barnum)."""
from __future__ import annotations

from engine.tu_vi.luu_nien_12_thang import (
    measure_jaccard_diversity,
    tinh_luu_nien_12_thang_tet,
)


def test_dinh_mui_2027_structure_citations_and_no_leap():
    res = tinh_luu_nien_12_thang_tet(
        birth_datetime_local="1990-05-15T08:30:00",
        gender="nam",
        nam_am_lich=2027,
    )
    assert res["zero_llm"] is True and res["zero_pii"] is True
    assert res["can_chi_nam"] == "Đinh Mùi"
    assert res["co_thang_nhuan"] is False
    assert res["phuong_an_nhuan"] is None
    assert res["tet_solar_date"] == "2027-02-06"
    assert len(res["van_12_thang"]) == 12
    assert [m["thang_am"] for m in res["van_12_thang"]] == list(range(1, 13))
    # Ngũ Hổ Độn năm Đinh (Đinh/Nhâm -> Nhâm Dần cho tháng Giêng)
    assert res["van_12_thang"][0]["can_chi_thang"] == "Nhâm Dần"
    assert res["van_12_thang"][1]["can_chi_thang"] == "Quý Mão"
    # Tỷ lệ nền & trích nguồn đầy đủ
    assert res["base_rate"]["cung_luu_nguyet_pct"] == 8.33
    assert len(res["citations"]) >= 4
    assert "không phải phán định số phận" in res["epistemic_note_vi"]


def test_at_ty_2025_leap_month_6_dual_option():
    res = tinh_luu_nien_12_thang_tet(
        birth_datetime_local="1992-08-20T14:15:00",
        gender="nữ",
        nam_am_lich=2025,
    )
    assert res["can_chi_nam"] == "Ất Tỵ"
    assert res["co_thang_nhuan"] is True
    assert res["thang_nhuan"] == 6
    pa = res["phuong_an_nhuan"]
    assert pa is not None
    assert pa["gan_thang_truoc"]["thang_am"] == 6
    assert pa["gan_thang_sau"]["thang_am"] == 7
    assert "Đằng Sơn" in pa["nguon_vi"]


def test_tu_hoa_phai_switch_mau_year_2028():
    # Năm Mậu Thân 2028: phái mặc định vs Trung Châu khác Hóa Khoa (Hữu Bật vs Thái Dương)
    d_def = tinh_luu_nien_12_thang_tet(
        birth_datetime_local="1990-05-15T08:30:00",
        gender="nam",
        nam_am_lich=2028,
    )
    d_tc = tinh_luu_nien_12_thang_tet(
        birth_datetime_local="1990-05-15T08:30:00",
        gender="nam",
        nam_am_lich=2028,
        tu_hoa_phai="trung_chau",
    )
    assert d_def["can_chi_nam"] == "Mậu Thân"
    assert d_def["luu_nien"]["tu_hoa_luu_nien"]["Khoa"]["star"] == "Hữu Bật"
    assert d_tc["luu_nien"]["tu_hoa_luu_nien"]["Khoa"]["star"] == "Thái Dương"


def test_anti_barnum_jaccard_24_profiles_low_overlap():
    profiles = [
        (
            f"{1980 + i}-{1 + (i % 12):02d}-{1 + (i * 5) % 26:02d}T{(i * 7) % 24:02d}:15:00",
            "nam" if i % 2 == 0 else "nữ",
        )
        for i in range(24)
    ]
    stats = measure_jaccard_diversity(profiles, nam_am_lich=2027)
    assert stats["n_profiles"] == 24
    assert stats["n_pairs"] == 276
    assert stats["mean_jaccard"] < 0.15, stats
    assert stats["min_jaccard"] == 0.0, stats
