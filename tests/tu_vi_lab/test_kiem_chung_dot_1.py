"""Kiểm thử thực chứng cho phòng thí nghiệm Tử Vi Đợt 1 (`scripts/tu_vi_lab/kiem_chung_dot_1.py`)."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

pytest.importorskip("scipy")
from engine.tu_vi import an_sao  # noqa: E402
from scripts.tu_vi_lab import kiem_chung_dot_1 as lab  # noqa: E402

SO_LIEU_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-1.json"


# ─── 1. Kiểm thử các hàm toán học & ca biên ──────────────────────────────────

def test_tu_vi_closed_form_matches_all_150_pairs():
    for cuc in (2, 3, 4, 5, 6):
        for day in range(1, 31):
            assert lab.tu_vi_closed_form(cuc, day) == an_sao.tu_vi_position(cuc, day)


@pytest.mark.parametrize("cuc,day", [(1, 1), (7, 1), (2, 0), (2, 31), (4, -5)])
def test_tu_vi_closed_form_rejects_invalid_inputs(cuc, day):
    with pytest.raises(ValueError):
        lab.tu_vi_closed_form(cuc, day)


def test_benjamini_hochberg_monotonic_and_bounded():
    assert lab.benjamini_hochberg([]) == []
    qs = lab.benjamini_hochberg([0.001, 0.04, 0.02, 0.5])
    assert len(qs) == 4
    assert all(0.0 <= q <= 1.0 for q in qs)
    # p=0.001 -> 0.004; p=0.02 -> 0.04; p=0.04 -> 0.0533; p=0.5 -> 0.5
    assert math.isclose(qs[0], 0.004, rel_tol=1e-6)
    assert math.isclose(qs[2], 0.04, rel_tol=1e-6)
    assert math.isclose(qs[1], 0.04 * 4 / 3, rel_tol=1e-6)
    assert math.isclose(qs[3], 0.5, rel_tol=1e-6)


def test_cohen_kappa_identity_and_chance():
    assert lab.cohen_kappa(["a", "b", "c"], ["a", "b", "c"]) == 1.0
    assert math.isclose(lab.cohen_kappa(["a", "a", "b", "b"], ["a", "b", "a", "b"]), 0.0, abs_tol=1e-9)
    assert lab.cohen_kappa([], []) == 0.0


def test_exact_loc_quyen_chain_counts():
    ec = lab._exact_single_chain_counts()
    assert ec["total_permutations"] == math.factorial(10)
    assert ec["single_chain_count"] == math.factorial(9)
    assert math.isclose(ec["p_chain_unrestricted"], 0.1, rel_tol=1e-9)
    # Đếm thực tế bằng inclusion-exclusion: derangement-adjusted total phải nằm trong (100k, 10!)
    assert 0.24 < ec["p_chain_given_no_self_loop"] < 0.255


def test_brightness_matrices_exact_counts():
    loaded = lab._load_brightness_matrices()
    assert sum(len(v) for v in loaded["labels"]["TT_161"].values()) == 161
    assert sum(len(v) for v in loaded["labels"]["TT_168"].values()) == 168
    assert sum(len(v) for v in loaded["labels"]["TB_168"].values()) == 168
    assert sum(len(v) for v in loaded["labels"]["TC_168"].values()) == 168


# ─── 2. Kiểm thử tệp số liệu thật đã xuất (`so-lieu-dot-1.json`) ─────────────

@pytest.fixture(scope="module")
def so_lieu() -> dict:
    assert SO_LIEU_PATH.exists(), f"Chưa có {SO_LIEU_PATH}; chạy scripts/tu_vi_lab/kiem_chung_dot_1.py trước."
    return json.loads(SO_LIEU_PATH.read_text(encoding="utf-8"))


def test_so_lieu_experiment_1_invariants(so_lieu):
    e1 = so_lieu["experiment_1"]
    assert e1["closed_form_tu_vi"]["verified_pairs"] == 150
    assert e1["closed_form_tu_vi"]["mismatches"] == []
    inv = e1["two_ring_invariants"]
    assert inv["thien_phu_mirror_dan_than_all_12"] is True
    assert inv["coincide_branches"] == ["Dần", "Thân"]
    assert inv["ring_offsets_exact_all_12"] is True
    assert inv["phu_tuong_opposite_sat_pha_tham_all_12"] is True
    assert len(inv["impossible_cach_cuc_verified"]) == 6
    assert all(x["verified_zero"] for x in inv["impossible_cach_cuc_verified"])

    k144 = e1["khuon_144_distribution"]
    assert k144["n_khuon"] == 144
    assert k144["total_charts"] == 518_400
    assert k144["exact_factorization_P_menh_x_P_tuvi"] is True
    assert e1["tu_vi_position_distribution"]["counts_over_518400"]
    assert sum(e1["tu_vi_position_distribution"]["counts_over_518400"].values()) == 518_400

    cc = e1["cach_cuc_518400"]
    assert cc["n_cach_runnable"] == 134
    assert cc["day_dependent_cach_found"] == []
    # Đối chiếu chéo với tan_suat lưu sẵn trong data/tu_vi/cach_cuc_toan_thu.json
    assert cc["max_abs_diff_vs_stored_tan_suat"] < 5e-4


def test_so_lieu_experiment_2_monte_carlo_integrity(so_lieu):
    e2 = so_lieu["experiment_2"]
    assert e2["n_permutations"] >= 10_000
    assert e2["n_tests_multiple_correction"] == 36
    tt_tb = e2["pairwise_agreement"]["TT_161_vs_TB_168"]
    assert tt_tb["n_common"] == 161
    assert tt_tb["exact_match"] == 54
    assert e2["three_way_agreement_161"]["n_common"] == 161
    assert len(e2["per_star_agreement"]) == 14
    for bk in ("TT_161", "TB_168", "TC_168"):
        res_bk = e2["hypothesis_tests_by_book"][bk]
        assert len(res_bk) == 12
        for hk, entry in res_bk.items():
            assert 0.0 < entry["p_primary"] <= 1.0
            assert 0.0 < entry["p_bonferroni_36"] <= 1.0
            assert 0.0 < entry["q_bh_36"] <= 1.0
            assert entry["verdict"] in ("ĐẠT_TÍN_HIỆU", "BÁC_BỎ"), hk


def test_so_lieu_experiment_3_tu_hoa_and_roadmap(so_lieu):
    e3 = so_lieu["experiment_3"]
    assert e3["n_schools"] == 5
    assert e3["agreed_cells_all_5_schools"] + e3["disputed_cells_count"] == 40
    assert e3["loc_quyen_chain"]["is_single_11_node_path"] is True
    assert e3["loc_quyen_chain"]["n_perm_mc"] >= 10_000
    assert e3["hoa_khoa_analysis"]["balance_mc_n"] >= 10_000
    assert len(e3["seven_hypotheses_wave_2"]) == 7
    assert all(e3["three_column_ceo"][k] for k in ("da_chung_minh", "gia_thuyet_mo", "me_lam_loai_bo"))
    # Đảm bảo Toan Thu giản thể không còn giữ trọn tính phân hoạch Dương = vòng Tử Vi
    assert e3["hoa_ky_bipartite"]["by_school"]["mac_dinh"]["can_duong_exact_tuvi_ring_minus_tuvi"] is True
    assert e3["hoa_ky_bipartite"]["by_school"]["toan_thu_gian_the"]["can_duong_exact_tuvi_ring_minus_tuvi"] is False
    # Không lộ trường dữ liệu nhạy cảm hay đường dẫn khóa bí mật trong JSON xuất ra
    raw = SO_LIEU_PATH.read_text(encoding="utf-8")
    for forbidden in ("192.168.", "oz-secrets", ".env", "api_key"):
        assert forbidden not in raw
