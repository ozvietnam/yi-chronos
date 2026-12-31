"""Kiểm thử thực chứng (TDD) cho phòng thí nghiệm Tử Vi Đợt 2 (`scripts/tu_vi_lab/kiem_chung_dot_2.py`)."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

pytest.importorskip("scipy")
from engine.tu_vi import an_sao  # noqa: E402
from scripts.tu_vi_lab import kiem_chung_dot_2 as lab2  # noqa: E402

SO_LIEU_2_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-2.json"


# ─── 1. Kiểm thử đơn vị & ca biên ────────────────────────────────────────────

def test_cuc_closed_form_matches_all_120_pairs():
    for ys_i, ys in enumerate(an_sao.STEMS_TVI):
        for b_i, br in enumerate(an_sao.BRANCHES_TVI):
            assert lab2.cuc_closed_form(ys_i, b_i) == an_sao.cuc_so(ys, br)


def test_cuc_closed_form_dan_tuat_and_mao_hoi_identity():
    for ys_i in range(10):
        assert lab2.cuc_closed_form(ys_i, 2) == lab2.cuc_closed_form(ys_i, 10)  # Dần == Tuất
        assert lab2.cuc_closed_form(ys_i, 3) == lab2.cuc_closed_form(ys_i, 11)  # Mão == Hợi


@pytest.mark.parametrize("ys_i,b_i", [(-1, 0), (10, 0), (0, -1), (0, 12), (99, 5)])
def test_cuc_closed_form_rejects_out_of_range(ys_i, b_i):
    with pytest.raises(ValueError):
        lab2.cuc_closed_form(ys_i, b_i)


def test_classify_di_ban_entry_three_buckets():
    assert lab2.classify_di_ban_entry({"ban_dang_dich": "诸吉合照", "ban_in_khac": "诸凶合照"}) == "dao_cuc_cat_hung"
    assert lab2.classify_di_ban_entry({"ban_dang_dich": "无祸危", "ban_in_khac": "有祸危"}) == "dao_cuc_cat_hung"
    assert lab2.classify_di_ban_entry({"ban_dang_dich": "天命", "ban_in_khac": "天机"}) == "nham_sao_can_chi_hanh"
    assert lab2.classify_di_ban_entry({"ban_dang_dich": "甲子辰", "ban_in_khac": "申子辰"}) == "nham_sao_can_chi_hanh"
    assert lab2.classify_di_ban_entry({"ban_dang_dich": "人仕", "ban_in_khac": "入仕"}) == "khac_cu_phap_tu_vung"


def test_tfidf_cosine_pure_numpy_small_corpus():
    docs = [
        "lãnh đạo uy quyền đế tinh quản lý tài chính",
        "lãnh đạo uy quyền tối cao địa vị",
        "tài chính tiền bạc kim loại cương trực",
    ]
    mat, vocab = lab2.build_tfidf_l2(docs)
    assert mat.shape[0] == 3
    assert mat.shape[1] == len(vocab)
    # Mỗi dòng chuẩn hóa L2 có chuẩn = 1
    norms = np.linalg.norm(mat, axis=1)
    assert np.allclose(norms, 1.0, atol=1e-9)
    # Tài liệu 0 giống tài liệu 1 hơn tài liệu 2? Ít nhất dương và đối xứng
    sim = mat @ mat.T
    assert math.isclose(float(sim[0, 0]), 1.0, abs_tol=1e-9)
    assert math.isclose(float(sim[0, 1]), float(sim[1, 0]), abs_tol=1e-9)
    assert float(sim[0, 1]) > float(sim[1, 2])


# ─── 2. Kiểm thử toàn vẹn trên `so-lieu-dot-2.json` ──────────────────────────

@pytest.fixture(scope="module")
def so_lieu_2() -> dict:
    assert SO_LIEU_2_PATH.exists(), f"Chưa có {SO_LIEU_2_PATH}; chạy scripts/tu_vi_lab/kiem_chung_dot_2.py trước."
    return json.loads(SO_LIEU_2_PATH.read_text(encoding="utf-8"))


def test_so_lieu_2_experiment_4_algebra_and_entropy(so_lieu_2):
    e4 = so_lieu_2["experiment_4"]
    assert e4["cuc_closed_form"]["verified_pairs"] == 120
    assert e4["cuc_closed_form"]["mismatches"] == []
    assert e4["cuc_closed_form"]["dan_eq_tuat_all_10"] is True
    assert e4["cuc_closed_form"]["mao_eq_hoi_all_10"] is True

    tiers = e4["info_theory_5_tiers"]
    assert len(tiers) == 5
    # Số trạng thái phân biệt và entropy phải không giảm theo độ sâu tầng sao
    for i in range(4):
        assert tiers[i]["n_distinct_states"] <= tiers[i + 1]["n_distinct_states"]
        assert tiers[i]["entropy_bits"] <= tiers[i + 1]["entropy_bits"] + 1e-9
    assert tiers[0]["n_distinct_states"] == 144

    mi = e4["mutual_information_12_palaces"]
    assert len(mi["mi_with_menh_bits"]) == 12
    assert mi["h_menh_bits"] > 0.0
    assert math.isclose(mi["mi_with_menh_bits"]["Mệnh"], mi["h_menh_bits"], abs_tol=1e-4)


def test_so_lieu_2_experiment_5_astronomy_and_calendar(so_lieu_2):
    e5 = so_lieu_2["experiment_5"]
    assert e5["n_days_1900_2050"] == 55_152
    assert e5["n_permutations"] >= 10_000
    assert len(e5["tu_vi_vs_planets_tests"]) == 8
    for row in e5["tu_vi_vs_planets_tests"]:
        assert 0.0 < row["p_perm"] <= 1.0
        assert 0.0 < row["p_bonferroni_8"] <= 1.0
        assert row["verdict"] in ("ĐẠT_TÍN_HIỆU", "BÁC_BỎ")

    # Chu kỳ Mộc Tinh phải xấp xỉ 11,86 năm và Thổ Tinh xấp xỉ 29,46 năm
    astro = e5["astronomical_cycles"]
    assert 11.7 < astro["jupiter_period_years"] < 12.1
    assert 29.0 < astro["saturn_period_years"] < 30.0
    assert 19.4 < astro["jupiter_saturn_synodic_years"] < 20.3

    # Lệch lịch VN vs TQ và lưới lịch sử thật
    diff = e5["vn_vs_cn_calendar_diff"]
    assert diff["n_days"] == 55_152
    assert 0 <= diff["days_any_diff"] < 55_152
    hist = e5["historical_vs_uniform_518400"]
    assert len(hist["lunar_day_counts"]) == 30
    assert len(hist["leap_month_counts"]) == 12
    assert 0.0 <= hist["khuon_144_tvd"] <= 1.0

    # Sai số giờ đồng hồ vs giờ Mặt Trời thật
    tst = e5["clock_vs_true_solar_time"]
    for city in ("ha noi", "ho chi minh", "da nang", "dien bien"):
        assert city in tst["period_1943_1975"]
        assert city in tst["period_1976_2025"]
        assert 0.0 <= tst["period_1943_1975"][city]["changed_hour_or_day_pct"] <= 100.0
        assert 0.0 <= tst["period_1976_2025"][city]["changed_hour_or_day_pct"] <= 100.0


def test_so_lieu_2_experiment_6_svd_and_tu_hoa(so_lieu_2):
    e6 = so_lieu_2["experiment_6"]
    assert e6["n_permutations"] >= 10_000
    for bk in ("TT_161", "TB_168", "TC_168"):
        sv = e6["svd_12_non_lum"][bk]
        assert len(sv["v1_by_chi"]) == 12
        assert 0.0 < sv["s1_var_share"] < 1.0
        assert sv["s1_var_share"] <= sv["s1_s2_var_share"] <= 1.0
        assert 0.0 < sv["p_s1"] <= 1.0
        assert 0.0 < sv["p_s1_s2"] <= 1.0
        assert "LOPO_ortho_plus_minus_3" in e6["cv_12_non_lum"][bk]

    assert "TB_vs_TC" in e6["tan_bien_smoothing_fisher"]
    assert "TB_vs_TT" in e6["tan_bien_smoothing_fisher"]
    assert "element_relation_by_school" in e6["tu_hoa_final_tests"]
    assert "walk_step_by_school" in e6["tu_hoa_final_tests"]


def test_so_lieu_2_experiment_7_philology_barnum_and_privacy(so_lieu_2):
    e7 = so_lieu_2["experiment_7"]
    assert e7["di_ban_101"]["total"] == 101
    assert sum(e7["di_ban_101"]["counts"].values()) == 101
    assert e7["q4_and_school_divergence"]["q4_total_lines"] == 786

    sem = e7["semantic_specificity"]
    assert sem["n_permutations"] >= 10_000
    assert 0.0 <= sem["sao_noi_dung"]["loocv_accuracy"] <= 1.0
    assert 0.0 < sem["sao_noi_dung"]["p_perm"] <= 1.0
    assert len(sem["cross_book_alignment"]) == 3

    cov = e7["contradiction_and_perturbation"]
    assert cov["total_charts"] == 518_400
    assert 0.0 <= cov["both_cat_and_hung_trung_complete_pct"] <= 100.0
    assert "shift_hour_plus_1" in cov["perturbation"]
    assert "shift_lunar_day_plus_1" in cov["perturbation"]

    # Không lộ khóa bí mật hay địa chỉ mạng nội bộ
    raw = SO_LIEU_2_PATH.read_text(encoding="utf-8")
    for forbidden in ("192.168.", "oz-secrets", ".env", "api_key"):
        assert forbidden not in raw
