"""Bộ kiểm thử TDD cho Đợt 4 — Giải Phẫu Tổ Hợp Sao Trên Cung Trong Luận Giải.

Bao phủ 4 thí nghiệm (`TN12`, `TN13`, `TN14`, `TN15 / W2-07`):
- TN12: Tô-pô tổ hợp `14` chính tinh, khóa cứng liên cung, pha loãng sát tinh
  `đồng cung vs hội chiếu`, bất biến `Lộc Tồn ↔ Kình Đà giáp`, và kiểm toán
  `UNSAT (0/518.400)` trên toàn bộ `4.182` luật đang bật + `14` luật `khong_the_co`.
- TN13: Đảo cực phi tuyến khi ghép tổ hợp, đồng thuận vs xung đột trực diện
  giữa `3` trường phái (`Toàn Thư`, `Trung Châu`, `Tân Biên`), kiểm định hoán vị
  tráo lá, và tự mâu thuẫn nội cung.
- TN14: Giải phẫu ngữ nghĩa hợp thành `goc_khi.json` (`32` sao), giải thích
  các luật chỉ định can năm (`toan_thu_q2.vi_nam`), và phân rã thông tin
  tương hỗ `I(Y; Cung, Sao, Điều kiện)`.
- TN15 (`W2-07`): Kiểm định mù đôi tổ hợp sao trên cung (`Trung Châu Q1`,
  `Toàn Thư Q1+Q2+Q3`, `Tân Biên`, `14 Bộ Phụ Tinh theo Thế`, `Đồng thuận 3 phái`)
  trên tập `40` lịch sử chuẩn vàng, `28` *Trích Thiên Tủy* nghiệm duy nhất,
  và `LOOCV Ridge` trên vector `97` ý đồng dạng.
"""

from __future__ import annotations

import math

import pytest

pytest.importorskip("scipy")

from scripts.tu_vi_lab import kiem_chung_dot_4 as kc4  # noqa: E402


def test_tn12_palace_combinatorial_topology_and_unsat_audit():
    res = kc4.run_tn12_combinatorial_topology_and_sat(n_stage1=600, check_stage2_exhaustive=True)

    topo = res["topology_14_stars"]
    assert topo["total_cells_12x12"] == 144
    assert topo["total_pairs_c14_2"] == 91
    assert topo["co_located_pairs"] == 24
    assert topo["never_meet_or_aspect_pairs"] > 0
    assert topo["entropy_given_menh_and_chi_bits"] == 0.0
    assert 0.0 <= topo["entropy_given_menh_stars_only_bits"] < 4.0

    # Phân phối cung VCD trên 12 vị trí Tử Vi
    assert set(topo["vcd_count_per_chart_dist"].values())
    assert sum(topo["vcd_count_per_chart_dist"].values()) == 12

    # Định lý pha loãng sát tinh & bất biến Lộc Tồn <-> Kình Đà giáp
    sat = res["sat_dilution_and_bo_phu_tinh"]
    assert sat["loc_ton_implies_kinh_da_giap_rate"] == 1.0
    assert sat["hoi_chieu_any_sat_rate"] > 0.75
    assert sat["dong_cung_any_sat_rate"] < 0.45
    assert sat["hoi_chieu_any_sat_rate"] > sat["dong_cung_any_sat_rate"] * 2.0
    assert len(sat["bo_phu_tinh_stats"]) == 14

    # Kiểm toán 4.183 luật đang bật + 13 luật khong_the_co (PR #399 mở khóa ma 71185: 4.182→4.183, 14→13)
    audit = res["rule_satisfiability_audit"]
    assert audit["total_parse_errors"] == 0
    assert audit["total_active_rules_checked"] == 4183
    assert audit["trung_chau_known_unsat_checked"] == 13
    assert audit["trung_chau_known_unsat_confirmed_zero"] == 13
    assert "active_zero_hit_candidates_stage1" in audit
    assert "active_confirmed_unsat_stage2" in audit


def test_tn13_nonlinear_interaction_and_cross_school_consensus():
    res = kc4.run_tn13_interaction_and_cross_school_consensus(
        n_charts=360, n_perm=1000, seed=kc4.SEED
    )

    nl = res["nonlinear_polarity_flip"]
    for school in ("toan_thu", "trung_chau", "tan_bien"):
        assert school in nl
        assert nl[school]["combo_rules_with_dong"] > 0
        assert 0.0 <= nl[school]["new_idea_rate"] <= 1.0
        assert 0.0 <= nl[school]["polarity_flip_rate"] <= 1.0

    cs = res["cross_school_consensus"]
    assert cs["charts_evaluated"] == 360
    assert cs["palace_instances"] == 360 * 12
    for pair in ("toan_thu__trung_chau", "toan_thu__tan_bien", "trung_chau__tan_bien"):
        p = cs["pairwise"][pair]
        assert p["comparable_palaces"] > 0
        assert 0.0 <= p["consensus_rate"] <= 1.0
        assert 0.0 <= p["antonym_clash_rate"] <= 1.0
        assert 0.0 <= p["mean_jaccard"] <= 1.0
        assert 0.0 <= p["p_perm_consensus"] <= 1.0

    # Tự mâu thuẫn nội cung khi gộp 3 phái
    sc = res["intra_palace_self_contradiction"]
    assert 0.0 <= sc["combined_3_schools_any_clash_rate"] <= 1.0
    for school in ("toan_thu", "trung_chau", "tan_bien"):
        assert 0.0 <= sc["per_school_any_clash_rate"][school] <= 1.0
    assert len(sc["by_palace_combined"]) == 11


def test_tn14_compositional_semantics_goc_khi_and_q2_year_stem():
    res = kc4.run_tn14_compositional_semantics_audit()

    gk = res["goc_khi_audit"]
    assert gk["stars_count"] == 32
    assert gk["total_derived"] == 465
    assert gk["total_khong_dan"] == 97
    assert math.isclose(gk["derivation_rate"], 465 / (465 + 97), abs_tol=1e-5)

    yn = res["year_stem_rule_explanation"]
    assert yn["q2_can_rules_checked"] >= 100
    assert 0.0 <= yn["q2_explained_rate"] <= 1.0
    assert yn["q3_can_rules_checked"] >= 0

    mi = res["mutual_information_decomposition"]
    assert mi["total_rule_idea_pairs"] > 500
    assert mi["h_idea_bits"] > 2.0
    assert 0.0 <= mi["i_idea_palace_bits"] <= mi["h_idea_bits"] + 1e-6
    assert mi["i_idea_palace_star_bits"] >= mi["i_idea_palace_bits"] - 1e-6
    assert mi["i_idea_palace_star_dk_bits"] >= mi["i_idea_palace_star_bits"] - 1e-6


def test_tn15_w2_07_palace_combination_blind_falsification():
    res = kc4.run_tn15_w2_07_palace_combo_blind_test(n_perm=2000, seed=kc4.SEED)

    assert "in_sample_q4" in res
    assert "out_of_sample_archival_40" in res
    assert "out_of_sample_ttt_unique_dates" in res
    assert "loocv_97_ideas_archival" in res
    assert res["bonferroni_tests_count"] >= 6

    arch = res["out_of_sample_archival_40"]
    for key in ("trung_chau_q1", "toan_thu_q123", "tan_bien", "bo_phu_tinh_14", "consensus_3_schools"):
        assert key in arch
        assert 0.0 <= arch[key]["auroc"] <= 1.0
        assert 0.0 <= arch[key]["p_perm_one_sided"] <= 1.0

    for k, pv in res["bonferroni_adjusted_p"].items():
        assert 0.0 <= pv <= 1.0
