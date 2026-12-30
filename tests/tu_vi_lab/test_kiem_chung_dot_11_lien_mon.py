# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 11: thông tin tương hỗ (MI) liên môn trên N=1.200 lá số tổng hợp."""
from __future__ import annotations

from scripts.tu_vi_lab.kiem_chung_dot_11_lien_mon import run_cross_paradigm_mi


def test_cross_paradigm_mutual_information_redundancy():
    res = run_cross_paradigm_mi(n=1200, seed=20271101)
    assert res["n"] == 1200
    assert res["llm_calls"] == 0
    assert res["pii_records"] == 0

    p = res["pairs"]
    # Tứ Hóa Lộc là hàm đơn trị của Can năm → MI == H(year_stem) (dư thừa 100%!)
    assert abs(p["year_stem_vs_hoa_loc"]["mi_bits"] - p["year_stem_vs_hoa_loc"]["h_x"]) < 1e-4
    # Chi năm và Hợp Tuổi với Đinh Mùi 2027 phụ thuộc cấu trúc rõ rệt
    assert p["year_branch_vs_hop_tuoi_2027"]["mi_bits"] > 1.0
    # Cung Mệnh (phụ thuộc tháng/giờ độc lập với năm) có MI gần 0 khi lấy mẫu độc lập
    assert p["year_branch_vs_menh_branch"]["mi_bits"] < 0.25
