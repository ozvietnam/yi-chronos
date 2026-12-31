"""Kiểm định tỷ lệ nền `inclusion_table` trên 1.120 tên Việt mô phỏng (Đợt 260)."""
from __future__ import annotations

from scripts.tu_vi_lab.kiem_dinh_ten_viet_day_du_1_9 import build_report


def test_vn_fullname_inclusion_baseline_1120_combos() -> None:
    rep = build_report()
    assert rep["schema"] == "vn_fullname_inclusion_baseline_v1"
    assert rep["surnames_count"] == 14
    assert rep["given_male_count"] == 20
    assert rep["given_female_count"] == 20
    assert rep["total_combos"] == 1120

    cohorts = rep["cohorts"]
    van = cohorts["nam_co_van"]
    assert van["combos"] == 280
    assert van["mean_letters"] == 11.32
    assert van["mean_missing_digits"] == 2.63
    assert van["pct_missing_ge_1"] == 99.42
    assert van["p_missing_pct"]["1"] == 0.0
    assert van["p_missing_pct"]["4"] == 0.0
    assert van["p_missing_pct"]["5"] == 0.0
    assert van["p_missing_pct"]["2"] == 64.06
    assert van["p_missing_pct"]["6"] == 66.5
    assert van["p_missing_pct"]["9"] == 59.79
    assert van["p_dominant_pct"]["5"] == 84.99
    assert van["p_above_avg_pct"]["5"] == 95.74

    thi = cohorts["nu_co_thi"]
    assert thi["combos"] == 280
    assert thi["mean_letters"] == 11.22
    assert thi["mean_missing_digits"] == 2.09
    assert thi["pct_missing_ge_1"] == 97.49
    assert thi["p_missing_pct"]["2"] == 0.0
    assert thi["p_missing_pct"]["8"] == 0.0
    assert thi["p_missing_pct"]["9"] == 0.0
    assert thi["p_missing_pct"]["4"] == 70.21
    assert thi["p_missing_pct"]["6"] == 66.5
    assert thi["p_dominant_pct"]["5"] == 67.24
    assert thi["p_above_avg_pct"]["5"] == 78.27

    # Không đệm: gần như 100% thiếu >= 1 chữ số
    assert cohorts["nam_khong_dem"]["pct_missing_ge_1"] == 99.94
    assert cohorts["nu_khong_dem"]["pct_missing_ge_1"] == 100.0
    assert cohorts["nam_khong_dem"]["p_missing_pct"]["6"] == 66.5
    assert cohorts["nu_khong_dem"]["p_missing_pct"]["6"] == 66.5

    # Tổng phân bố số chữ số thiếu mỗi nhóm khớp 100% (dung sai làm tròn)
    for c in cohorts.values():
        assert 99.9 <= sum(c["missing_count_dist_pct"].values()) <= 100.1
