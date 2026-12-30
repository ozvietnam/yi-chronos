"""Kiểm thử Đợt 21 Tử Vi:
1. `thien_quan_36_archetypes.json` là phân hoạch cân bằng 3 ô (`10/10` giờ đủ dữ liệu
   đều là hoán vị đủ 3 nhãn, `p_iid < 1e-6`, báo cáo cả độ nhạy 34 ô và 33 ô chặt).
2. Toàn bộ `54 / 54` luật `data/tu_vi/luat_van_han.json` (ADR-0046) đều kích hoạt thật
   qua đúng đường sản xuất `dai_van_block` / `luu_nien_block` + `luat_van.cho_khoi`.
"""
from __future__ import annotations

from scripts.tu_vi_lab.kiem_chung_dot_21_thien_quan_van_han import (
    audit_luat_van_han,
    audit_thien_quan_36,
)


def test_dot21_thien_quan_36_balanced_3_bucket_partition() -> None:
    res = audit_thien_quan_36()
    assert res["n_archetypes"] == 36
    assert res["unnamed_cung_count"] == 24
    assert res["total_non_missing_hours"] == 10
    assert res["full_3_outcome_permutation_hours"] == 10
    assert res["p_all_non_missing_hours_are_full_perm_under_iid_uniform"] < 1e-6

    s34 = res["sensitivity_34_cells_incl_mother_q"]
    assert s34["clean_cells"] == 34
    assert s34["dist"]["khac_mau"] == 12
    assert s34["dist"]["vo_khac"] == 11
    assert s34["dist"]["khac_phu"] == 11
    assert s34["entropy_ratio_to_uniform"] > 0.999

    s33 = res["sensitivity_33_cells_strict_excl_mother_q"]
    assert s33["clean_cells"] == 33
    assert s33["dist"]["khac_mau"] == 11
    assert s33["dist"]["vo_khac"] == 11
    assert s33["dist"]["khac_phu"] == 11
    assert s33["entropy_ratio_to_uniform"] == 1.0


def test_dot21_luat_van_han_all_54_rules_alive_via_cho_khoi() -> None:
    res = audit_luat_van_han()
    assert res["verified_via_real_cho_khoi"] is True
    assert res["total_rules"] == 54
    assert res["rules_fired_final"] == 54
    assert res["rules_zero_final"] == []
    assert len(res["rare_witnesses_verified"]) == 27
    assert res["rules_fired_stage1"] == 29
    assert res["van_evaluations_total"] == 1347
    assert res["rare_witnesses_verified"]["50005"]["van"].startswith("DV3 ")
    assert "Thân" in res["rare_witnesses_verified"]["50005"]["van"]
    assert res["rare_witnesses_verified"]["50037"]["van"].startswith("DV9 ")
    assert res["rare_witnesses_verified"]["50050"]["van"].startswith("2010 ")
    assert res["nang_dist"] == {"": 52, "tang": 2}
    assert res["rules_with_tru_suppression"] == 4
