# -*- coding: utf-8 -*-
"""Kiểm thử phản hồi đối thoại ngang 0050 từ Viện Nhân Tướng trên Trang Hội Tụ."""
from __future__ import annotations

from engine.cross_paradigm.trang_hoi_tu import PARADIGM_GUARD, build_trang_hoi_tu


def test_paradigm_guard_and_axes_labels_clean_for_customers():
    assert "ADR-0002" not in PARADIGM_GUARD
    assert "Iron Rule" not in PARADIGM_GUARD

    out = build_trang_hoi_tu(
        birth_datetime_local="1990-05-15T08:30:00",
        gender="nam",
        birth_province="Hà Nội",
        as_of_datetime_local="2027-02-10T09:00:00",
    )
    assert out["overview"]["axes_active"] == ["t_0", "t_now"]
    assert out["overview"]["axes_active_labels_vi"] == ["Bản đồ gốc lúc sinh", "Bối cảnh hiện tại"]
    assert "ADR-0002" not in out["paradigm_guard"]
    assert "Iron Rule" not in out["paradigm_guard"]
    assert "mốc soi năm 2027" in out["school_details"]["tu_vi"]["summary_vi"]


def test_tu_vi_summary_enriches_da_ty_dual_chart_context():
    out = build_trang_hoi_tu(
        birth_datetime_local="2000-02-04T23:30:00",
        gender="nữ",
        birth_province="TP. Hồ Chí Minh",
        zi_convention="late",
        as_of_datetime_local="2027-02-10T09:00:00",
    )
    summary = out["school_details"]["tu_vi"]["summary_vi"]
    assert "Giờ Dạ Tý 23:00–23:59" in summary
    assert "giữ ngày gốc 00:00" in summary
    assert "mốc soi năm 2027" in summary

    # Hồi quy ca 1999-04-05T23:30 (14/14 chính tinh đổi cung dù cả 2 đều Vô Chính Diệu)
    out_vcd = build_trang_hoi_tu(
        birth_datetime_local="1999-04-05T23:30:00",
        gender="nam",
        zi_convention="early",
        as_of_datetime_local="2027-02-10T09:00:00",
    )
    s_vcd = out_vcd["school_details"]["tu_vi"]["summary_vi"]
    assert "2 lá đổi cấu trúc Mệnh/chính tinh/Cục" in s_vcd

    # Ca 1990-01-02T23:30: 14 chính tinh và Cục trùng, vẫn nêu rõ khác ngày âm/phụ tinh
    out_same = build_trang_hoi_tu(
        birth_datetime_local="1990-01-02T23:30:00",
        gender="nam",
        zi_convention="early",
        as_of_datetime_local="2027-02-10T09:00:00",
    )
    s_same = out_same["school_details"]["tu_vi"]["summary_vi"]
    assert "2 lá cùng chính tinh & Cục (khác ngày âm/phụ tinh)" in s_same
