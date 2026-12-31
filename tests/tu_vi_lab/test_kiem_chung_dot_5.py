"""Bộ kiểm thử TDD (Đỏ -> Xanh) cho Đợt 5 (TN16–TN19) — Viện Tử Vi Thực Chứng.

Bao phủ 4 thí nghiệm mới:
- TN16: Đại số Tam Vòng Thiên–Địa–Nhân (Lộc Tồn × Thái Tuế × Tràng Sinh + Thân Cư),
  bất biến Nam `Mộc Dục ∩ Lộc Tồn ∈ TPTC == 0`, lệch phân phối `5 Bậc Tuổi`, và
  kiểm toán `119` luật `ham_so_han.json` + `20` đính chính `sua_cung_ham_so.json`.
- TN17: Cầu nối `Chiếu Đởm Kinh 1445` ↔ `Toàn Thư`, 3 lối `Hỏa–Linh` (giải mã
  nghi án `toan_thu_q3:10102`), và phân loại `101` dị bản `di_ban_toan_thu.json`.
- TN18: Toán học Định giờ sinh (`tim_gio.py`, entropy & nhiễu 20%) và `10.000`
  cặp đối chứng ngẫu nhiên `Hợp Hôn` (`hop_hon.py`).
- TN19: Đối đầu mù liên viện (`Tử Vi` vs `Bát Tự` vs `Song Phái 50D`) trên cùng
  tập `100` nhân vật lịch sử (`91` có giờ ghi chép), `20.000` hoán vị, `Bonferroni × 6`,
  và bảng lực thống kê `ADR-0002`.
"""

from __future__ import annotations

import math

import pytest

pytest.importorskip("scipy")

from scripts.tu_vi_lab import kiem_chung_dot_5 as kc5  # noqa: E402


def test_tn16_tam_vong_lattice_and_moc_duc_invariant():
    res = kc5.run_tn16()
    lat = res["tam_vong_lattice"]
    assert lat["equivalence_classes"] == 17_280
    assert lat["total_chart_space"] == 518_400
    inv = lat["gender_moc_duc_loc_ton_tptc"]
    assert inv["nam_count"] == 0
    assert inv["nam_total"] == 259_200
    assert inv["nu_count"] > 0
    assert inv["nu_total"] == 259_200
    assert isinstance(lat["zero_invariants"], list) and len(lat["zero_invariants"]) >= 1
    assert isinstance(lat["certain_invariants"], list)


def test_tn16_bac_tuoi_and_tam_hop_loc_distribution():
    res = kc5.run_tn16()
    bt = res["bac_tuoi_60"]
    assert sum(bt["counts"].values()) == 60
    assert set(bt["counts"].keys()) == {"1", "2", "3", "4", "5"}
    assert bt["chi_square"] >= 0.0
    assert 0.0 <= bt["p_value"] <= 1.0
    thl = res["tam_hop_loc_60"]
    assert thl["total_pairs"] == 60
    assert 0 < thl["huong_loc_count"] < 60


def test_tn16_ham_so_han_119_audit():
    res = kc5.run_tn16()
    hs = res["ham_so_han_audit"]
    assert hs["total_rules"] >= 119
    assert hs["parse_errors"] == 0
    assert hs["matched_rules"] + hs["unsat_rules"] == hs["total_rules"]
    assert 0.0 <= hs["match_rate_mean"] <= 1.0
    sc = res["sua_cung_ham_so_summary"]
    assert sc["dong_count"] == 7
    assert sc["y_count"] == 13
    assert sc["total_corrections"] == 20


def test_tn17_chieu_dom_kinh_vs_toan_thu_orthogonality():
    res = kc5.run_tn17()
    cdk = res["chieu_dom_vs_toan_thu"]
    assert cdk["equivalence_classes_scanned"] == 17_280
    assert cdk["cdk_unique_configs"] > 0
    assert cdk["cdk_entropy_bits"] > 0.0
    assert cdk["inverted_polarity_note"] is True
    assert 0.0 <= cdk["nmi_menh_score"] <= 1.0
    assert -1.0 <= cdk["spearman_rho_menh"] <= 1.0
    assert 0.0 < cdk["p_perm_spearman"] <= 1.0


def test_tn17_ba_loi_hoa_linh_and_q3_10102_resolution():
    res = kc5.run_tn17()
    hl = res["ba_loi_hoa_linh"]
    assert hl["combos_scanned"] == 1_440
    assert hl["co_located_hoa_linh"]["Trung Châu"] == 0
    assert hl["co_located_hoa_linh"]["Phần lớn sách Việt"] > 0
    assert hl["q3_10102_resolved_by_school_switch"] is True
    for pair in (
        "Trung Châu__Toàn Thư",
        "Trung Châu__Phần lớn sách Việt",
        "Toàn Thư__Phần lớn sách Việt",
    ):
        assert 0.0 <= hl["pairwise_exact_match_rate"][pair] <= 1.0
    tl = hl["tham_hoa_linh_switch_rate_518k"]
    assert 0.0 < tl["trung_chau_vs_viet"] <= 1.0
    assert 0.0 < tl["trung_chau_vs_toan_thu"] <= 1.0


def test_tn17_di_ban_toan_thu_101_classification():
    res = kc5.run_tn17()
    db = res["di_ban_toan_thu"]
    assert db["quyen_1_count"] == 28
    assert db["quyen_2_count"] == 73
    assert db["total_count"] == 101
    assert sum(db["categories"].values()) == 101


def test_tn18_rectification_entropy_and_noise():
    res = kc5.run_tn18()
    rt = res["rectification_tim_gio"]
    assert rt["n_synthetic_profiles"] == 200
    assert math.isclose(rt["prior_entropy_12_bits"], round(math.log2(12), 5), abs_tol=1e-5)
    k12 = rt["scenario_khong_biet_12"]
    assert k12["oracle"]["mean_posterior_entropy_bits"] < rt["prior_entropy_12_bits"]
    assert k12["oracle"]["top1_acc"] > k12["random"]["top1_acc"]
    for mode in ("oracle", "noisy_20", "random"):
        m = k12[mode]
        assert 0.0 <= m["top1_acc"] <= 1.0
        assert 0.0 <= m["top2_acc"] <= 1.0
        assert m["top2_acc"] >= m["top1_acc"]
        assert 0.0 <= m["false_confident_rate"] <= 1.0
    assert rt["infant_skull_method_2"]["max_bits"] <= math.log2(12)


def test_tn18_hop_hon_10000_monte_carlo():
    res = kc5.run_tn18()
    hh = res["hop_hon_monte_carlo"]
    assert hh["n_pairs"] == 10_000
    assert 0.0 <= hh["mean_score"] <= 100.0
    assert hh["std_score"] >= 0.0
    assert math.isclose(sum(hh["tier_rates"].values()), 1.0, abs_tol=1e-3)
    assert 0.0 <= hh["dual_barnum_rate"] <= 1.0
    assert set(hh["component_variance_corr"].keys()) == {
        "truc_cuong_nhu",
        "tu_vi",
        "bat_tu",
        "ha_lac",
        "con_cai",
    }
    sens = hh["hour_shift_plus_1_sensitivity"]
    assert 0.0 <= sens["tier_change_rate"] <= 1.0
    assert 0.0 <= sens["ung_nhau_flip_rate"] <= 1.0


def test_tn19_cohort_100_integrity():
    res = kc5.run_tn19()
    cs = res["cohort_summary"]
    assert cs["n_total"] == 100
    assert cs["n_van_nghe"] == 50
    assert cs["n_quan_chinh_khoa"] == 50
    assert cs["n_with_recorded_hour"] == 91
    assert cs["max_death_year"] <= 2015


def test_tn19_six_blind_tests_and_bonferroni():
    res = kc5.run_tn19()
    tests = res["tests_6"]
    assert res["bonferroni_m"] == 6
    assert res["mc_perms"] == 20_000
    expected_keys = {
        "L1_domain_classic_tu_vi",
        "L2_recorded_hour_vs_11_wrong",
        "L3_van_han_trung_chau_peak_vs_adverse",
        "L4_ham_so_han_119_peak_vs_adverse",
        "L5_loocv_ridge_tu_vi_25d",
        "L6_loocv_ridge_song_phai_50d",
    }
    assert set(tests.keys()) == expected_keys
    assert tests["L3_van_han_trung_chau_peak_vs_adverse"]["n_zero"] < 91
    for t in tests.values():
        assert 0.0 < t["p_raw"] <= 1.0
        assert 0.0 < t["p_bonf_6"] <= 1.0
        assert t["verdict"] in ("ĐẠT", "BÁC BỎ")


def test_tn19_cross_institute_comparison_with_bat_tu():
    res = kc5.run_tn19()
    cmp_bt = res["cross_institute_vs_bat_tu"]
    assert "yi_bat_tu_M1_verdict_delta" in cmp_bt
    assert "yi_bat_tu_M6_ridge_25d_auroc" in cmp_bt
    assert 0.0 <= cmp_bt["yi_bat_tu_M6_ridge_25d_auroc"] <= 1.0
    assert 0.0 <= cmp_bt["yi_tu_vi_L5_ridge_25d_auroc"] <= 1.0
    assert 0.0 <= cmp_bt["song_phai_L6_ridge_50d_auroc"] <= 1.0
    assert "pillar_ablation_confounder_audit" in cmp_bt
    assert "year_10_auroc" in cmp_bt["pillar_ablation_confounder_audit"]


def test_tn19_statistical_power_adr0002():
    res = kc5.run_tn19()
    pw = res["statistical_power_adr0002"]
    assert pw["mde_auroc_n40_bonf6_80pct"] > pw["mde_auroc_n100_bonf6_80pct"]
    assert pw["required_n_for_auroc_060_80pct"] >= 300
