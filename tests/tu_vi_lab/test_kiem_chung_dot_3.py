"""Bộ kiểm thử TDD cho Đợt 3 — Viện Tử Vi Thực Chứng (yi-tu-vi).

Bao phủ 4 thí nghiệm cuối (`TN8`, `TN9`, `TN10`, `TN11 / W2-07`) và hàm kiểm
định mù đôi dùng lại `run_w2_07_blind_protocol`:
- TN8: Giải phẫu pháp y 114 lá số mẫu cổ *Toàn Thư* Quyển 4 + đối chiếu niên đại
  lịch sử + kiểm định Monte Carlo thiên kiến chọn/bịa lá số.
- TN9: Phả hệ văn bản 600 năm (*Đạo Tạng* 1445 CE / 18 Phi Tinh → *Toàn Thư*
  cuối Minh → 26 sách Tứ Hóa & 4 bảng Độ Sáng hiện đại).
- TN10: Toán học động lực học Vận Hạn (`Đại Vận`, `Lưu Niên`) & tần suất báo
  động kép thời gian (`Temporal Barnum / Hazard Base-Rate`).
- TN11 (`W2-07`): Kiểm định mù đôi thực nghiệm trên tập lịch sử công khai ngoài
  tập mẫu (0 dữ liệu khách hàng đời tư), tập Tứ Trụ duy nhất *Trích Thiên Tủy*,
  và phép thử thời gian nội cá nhân (`within-person crisis-year permutation`).
"""

from __future__ import annotations

import math

import numpy as np
import pytest

pytest.importorskip("scipy")

from scripts.tu_vi_lab import kiem_chung_dot_3 as kc3  # noqa: E402


def test_w2_07_blind_protocol_separates_signal_from_noise():
    rng = np.random.default_rng(12345)
    # Tín hiệu rõ ràng -> AUROC cao, p nhỏ
    y_sig = np.array([1] * 25 + [0] * 25)
    s_sig = np.concatenate([rng.normal(2.0, 0.8, 25), rng.normal(-2.0, 0.8, 25)])
    res_sig = kc3.run_w2_07_blind_protocol(s_sig, y_sig, n_perm=5000, seed=42)

    for key in (
        "n_total",
        "n_pos",
        "n_neg",
        "diff_means",
        "null_mean",
        "null_sd",
        "auroc",
        "brier_score",
        "p_perm_one_sided",
        "p_perm_two_sided",
    ):
        assert key in res_sig

    assert res_sig["n_total"] == 50
    assert res_sig["n_pos"] == 25
    assert res_sig["n_neg"] == 25
    assert res_sig["auroc"] > 0.95
    assert res_sig["brier_score"] < 0.15
    assert res_sig["p_perm_one_sided"] < 0.001

    # Nhiễu thuần túy -> AUROC gần 0.5, p không có ý nghĩa
    y_null = np.array([1] * 30 + [0] * 30)
    s_null = rng.normal(0.0, 1.0, 60)
    res_null = kc3.run_w2_07_blind_protocol(s_null, y_null, n_perm=5000, seed=99)
    assert 0.25 <= res_null["auroc"] <= 0.75
    assert res_null["p_perm_two_sided"] > 0.05


def test_w2_07_blind_protocol_handles_constant_scores():
    y = np.array([1, 1, 0, 0, 1, 0])
    s = np.ones(6) * 3.0
    res = kc3.run_w2_07_blind_protocol(s, y, n_perm=1000, seed=7)
    assert math.isclose(res["auroc"], 0.5, abs_tol=1e-9)
    assert math.isclose(res["diff_means"], 0.0, abs_tol=1e-9)
    assert math.isclose(res["brier_score"], 0.25, abs_tol=1e-9)
    assert res["p_perm_one_sided"] >= 0.99


def test_tn8_forensic_114_q4_charts():
    res = kc3.run_tn8_q4_forensics(n_perm=2000, seed=kc3.SEED)

    assert res["total_charts"] == 114
    assert res["missing_birth_line_count"] == 1
    assert res["valid_birth_line_count"] == 113
    assert res["phan_xu_count"] == 13
    assert res["impossible_cuc_label_count"] == 4
    impossible_ids = {row["id"] for row in res["impossible_cuc_labels"]}
    assert {2, 38, 96, 102}.issubset(impossible_ids)

    # Các lá lệch vị trí Tử Vi vẽ trên hình so với ngày sinh in
    assert res["lech_ngay_count"] >= 6
    lech_ids = {row["id"] for row in res["lech_ngay_rows"]}
    assert {3, 5, 19, 73, 77, 98}.issubset(lech_ids)

    # Kiểm toán OCR 14 chính tinh
    ocr = res["ocr_14_stars_audit"]
    assert ocr["total_star_observations"] > 500
    assert 0.0 <= ocr["match_rate_vs_calc"] <= 1.0
    assert ocr["match_rate_vs_drawn_tv"] >= ocr["match_rate_vs_cuc_in"] - 1e-6

    # Kiểm toán niên đại lịch sử & terminus post quem
    hist = res["historical_chronology_audit"]
    assert hist["audited_count"] >= 25
    assert hist["fictional_count"] >= 1
    fictional_ids = {r["id"] for r in hist["rows"] if r["status"] == "fictional"}
    assert 110 in fictional_ids  # Điêu Thuyền
    assert hist["mismatch_year_ganzhi_count"] >= 10
    assert hist["terminus_post_quem_year"] >= 1568

    # Kiểm định Monte Carlo thiên kiến chọn/bịa cách cục
    mc = res["monte_carlo_selection_bias"]
    assert mc["n_perm"] == 2000
    assert mc["n_noble"] > mc["n_poor_early_death"] > 0
    assert 0.0 <= mc["noble_vs_population"]["p_perm_one_sided"] <= 1.0
    assert 0.0 <= mc["noble_vs_poor"]["p_perm_one_sided"] <= 1.0


def test_tn9_textual_phylogeny_600_years():
    res = kc3.run_tn9_textual_phylogeny()

    dt = res["dao_tang_1445_vs_toan_thu"]
    assert dt["dao_tang_chars"] > 100000
    # Đạo Tạng 1445 có 0 lần xuất hiện 8 chính tinh cốt lõi của hệ Toàn Thư
    for star_zh in ("武曲", "天同", "廉貞", "天府", "貪狼", "巨門", "天相", "天梁"):
        assert dt["toan_thu_core_14_counts"][star_zh] == 0
    assert dt["napt_am_cuc_total_count"] == 0
    assert dt["tu_hoa_total_count"] == 0
    # Và có đủ dấu vết Bát Tự + hệ 18 Phi Tinh Chiếu Đởm Kinh
    assert dt["bazi_term_counts"]["八字"] >= 1
    assert dt["bazi_term_counts"]["用神"] >= 1
    assert dt["cdk_present_count"] >= 16

    ent = res["information_jump_cdk_vs_toan_thu"]
    assert ent["cdk_unique_configs"] <= 1728
    assert ent["cdk_entropy_bits"] <= math.log2(1728) + 1e-5
    assert ent["toan_thu_unique_configs"] == 456192
    assert ent["entropy_gain_bits"] > 7.5
    assert ent["resolution_multiplier"] > 200.0

    th = res["tu_hoa_phylogeny"]
    assert th["full_table_books"] == 22
    assert th["partial_mention_books"] == 4
    assert th["total_books"] == 26
    assert set(th["unanimous_stems"]) == {"Giáp", "Ất", "Bính", "Đinh", "Kỷ", "Quý"}
    assert set(th["divergent_stems"].keys()) == {"Mậu", "Canh", "Tân", "Nhâm"}

    ds = res["do_sang_4_book_phylogeny"]
    assert len(ds["books"]) == 4
    pair_tb_lg = ds["pairwise"]["tan_bien__luan_giai"]
    assert pair_tb_lg["common_cells"] == 147
    assert pair_tb_lg["exact_matches"] == 146
    assert math.isclose(pair_tb_lg["exact_rate"], 146 / 147, abs_tol=1e-6)


def test_tn10_van_han_temporal_dynamics():
    res = kc3.run_tn10_van_han_mechanics(n_charts=120, n_years=60, seed=kc3.SEED)

    cyc = res["periodicity_and_sensitivity"]
    assert cyc["dai_van_full_cycle_years"] == 120
    assert cyc["luu_nien_stem_branch_cycle_years"] == 60
    assert cyc["luu_nien_palace_cycle_years"] == 12
    assert cyc["luu_tinh_tu_hoa_cycle_years"] == 10
    assert set(cyc["cuc_start_age_distribution"].keys()) == {"2", "3", "4", "5", "6"}
    assert sum(cyc["cuc_start_age_distribution"].values()) == 518400
    assert 0.0 < cyc["hour_shift_1h_changes_cuc_rate"] < 1.0
    assert 0.0 < cyc["hour_shift_1h_changes_dv_age35_palace_rate"] < 1.0

    # Khớp đối chiếu với engine gốc van_han.py & luat_van.py trên 20 mẫu
    assert res["parity_check"]["samples_checked"] == 20
    assert res["parity_check"]["phi_hoa_mismatches"] == 0
    assert res["parity_check"]["thuong_su_mismatches"] == 0

    barnum = res["temporal_barnum_rates"]
    assert barnum["total_person_years"] == 120 * 60
    for key in (
        "song_ky_rate",
        "loc_ky_xung_rate",
        "song_loc_rate",
        "luu_kinh_or_da_hit_rate",
        "thuong_su_alert_rate",
        "any_warning_rate",
        "any_positive_rate",
        "simultaneous_warning_and_positive_rate",
        "decade_any_warning_rate",
    ):
        assert 0.0 <= barnum[key] <= 1.0
    assert barnum["simultaneous_warning_and_positive_rate"] > 0.25


def test_tn11_w2_07_archival_cohorts_and_falsification():
    # Kiểm tra toàn vẹn tập 40 nhân vật lịch sử chuẩn vàng (0 trùng Q4, 0 lỗi sxtwl)
    cohort = kc3.build_archival_historical_cohort()
    assert len(cohort) == 40
    assert sum(1 for c in cohort if c["label"] == 1) == 20
    assert sum(1 for c in cohort if c["label"] == 0) == 20
    for c in cohort:
        assert c["solar_year"] <= 1915
        assert 1 <= c["lunar_month"] <= 12
        assert 1 <= c["lunar_day"] <= 30
        if c["label"] == 0:
            assert c["crisis_year"] is not None
            assert c["crisis_year"] > c["solar_year"]

    # Chạy bản nhẹ (2,000 hoán vị) trong unit test để nhanh
    res = kc3.run_tn11_w2_07_blind_benchmark(n_perm=2000, seed=kc3.SEED)
    assert "in_sample_q4" in res
    assert "out_of_sample_archival_40" in res
    assert "out_of_sample_ttt_unique_dates" in res
    assert "within_person_crisis_year" in res
    assert "loocv_multifeature_archival" in res

    wp = res["within_person_crisis_year"]
    assert wp["n_persons"] == 20
    assert wp["window_years"] == 11
    assert 0.0 <= wp["p_perm_one_sided"] <= 1.0

    # Hiệu chỉnh đa giả thuyết Bonferroni đã được tính
    assert res["bonferroni_tests_count"] >= 5
    for k, p_b in res["bonferroni_adjusted_p"].items():
        assert 0.0 <= p_b <= 1.0
