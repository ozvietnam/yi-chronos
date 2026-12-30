# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 3 Đón Tết: So sánh 6 trường phái Tử Vi & Hợp Tuổi Đầu Năm (đối xứng 3.600 cặp)."""
from __future__ import annotations

from engine.tu_vi.so_sanh_6_phai_hop_tuoi import (
    hop_tuoi_dau_nam,
    quet_ty_le_nen_hop_tuoi,
    so_sanh_6_phai_la_so,
)


def test_so_sanh_6_phai_mau_canh_nham_vs_giap():
    # Năm Mậu Thân 2028: có bất đồng Hóa Khoa giữa mặc định và Trung Châu
    r_mau = so_sanh_6_phai_la_so(
        birth_datetime_local="1990-05-15T08:30:00",
        gender="nam",
        nam_tham_chieu=2028,
    )
    assert r_mau["tong_so_phai"] == 6
    assert r_mau["co_bat_dong_phai"] is True
    assert "Khoa" in r_mau["hoa_bat_dong"]
    dang_son = [p for p in r_mau["cac_phai"] if p["id"] == "dang_son"][0]
    assert dang_son["epistemic_flag"] == "metaphor_not_proof"

    # Năm Giáp: cả 6 phái đồng thuận 100% Tứ Hóa
    r_giap = so_sanh_6_phai_la_so(
        birth_datetime_local="1984-05-15T08:30:00",
        gender="nam",
    )
    assert r_giap["dong_thuan_tu_hoa_pct"] == 100.0
    assert r_giap["co_bat_dong_phai"] is False
    # Kiểm bảng độ sáng tải được cả 3 bảng và đo trên > 150 ô thật
    assert len(r_giap["do_sang_agreement"]["tables_loaded"]) == 3
    for pair_stats in r_giap["do_sang_agreement"]["pairwise_agreement"].values():
        assert pair_stats["common_cells"] >= 150
        assert 0.0 < pair_stats["exact_match_pct"] < 100.0


def test_hop_tuoi_dau_nam_symmetric_and_full_3600_base_rate():
    # Kiểm giao hoán trên cặp bất kỳ
    a = hop_tuoi_dau_nam(1990, 1996, nam_tet=2027)
    b = hop_tuoi_dau_nam(1996, 1990, nam_tet=2027)
    assert a == b
    assert a["chi_rel"] == "luc_xung"  # Ngọ - Tý
    assert "không phải kiêng kỵ định mệnh" in a["epistemic_note_vi"]

    stats = quet_ty_le_nen_hop_tuoi()
    assert stats["asymmetry_violations"] == 0
    assert sum(stats["chi_144_counts"].values()) == 144
    assert sum(stats["hoa_giap_3600_bands"].values()) == 3600
    assert stats["chi_144_counts"]["luc_xung"] == 12
    assert stats["chi_144_counts"]["luc_hop"] == 12
    assert stats["chi_144_counts"]["tam_hop"] == 24
