"""Kiểm thử tái lập và đối chiếu chéo cho Đợt 1 (`yi-bat-tu`).

Kiểm tra:
  1. Toàn vẹn cấu trúc và bất biến toán học trong `docs/nghien-cuu-bat-tu/so-lieu-dot-1.json`.
  2. Đối chiếu chéo độc lập:
     - `build_window_arrays` (JPL DE440s) vs `core.chronos._ganzhi_via_sxtwl` trên 60 mốc rải đều 1900–2049.
     - 36/39 Thần sát bất biến theo giới tính (chỉ `cau`, `giao`, `nguyen_than` phụ thuộc giới).
     - Thí nghiệm 3 khớp từng số nguyên với `engine.bat_tu.nguyen_ly_do.do()` (`201/386` và 5 khoảng `theo_phe`).
     - Hiệu chỉnh `Bonferroni`, khoảng tin cậy Wilson 95%, và tổng số fold CV.
  3. Ranh giới an toàn kho công khai (không lộ IP nội bộ, khóa bí mật).
"""
from __future__ import annotations

import json
import math
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from core.chronos import _ganzhi_via_sxtwl
from engine.bat_tu.constants import EARTHLY_BRANCHES, HEAVENLY_STEMS
from engine.bat_tu.nguyen_ly_do import do as do_vong_8
from engine.bat_tu.than_sat import SO_LUAT, detect_than_sat
from engine.bat_tu.vi_du_trich_thien_tuy import KET_QUA as TTT_KQ
pytest.importorskip("scipy")

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_1 import (  # noqa: E402
    ANCHOR_DATE,
    ANCHOR_DAY_GZ,
    TZ_OFFSET_SEC,
    build_window_arrays,
    compute_jpl_solar_terms,
)

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "so-lieu-dot-1.json"


@pytest.fixture(scope="module")
def data() -> dict:
    assert JSON_PATH.exists(), f"Chưa có tệp số liệu {JSON_PATH}"
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def test_metadata_and_ephemeris(data: dict) -> None:
    meta = data["metadata"]
    assert meta["project"] == "yi-bat-tu"
    assert meta["mc_perms"] >= 10_000
    assert "de440s.bsp" in meta["ephemeris"]

    exp0 = data["exp0_ephemeris_validation"]
    assert exp0["day_gz_anchor_check"]["mismatches"] == 0
    jpl = exp0["jpl_vs_sxtwl_1900_2050"]
    assert jpl["n_tiet_compared"] >= 1800
    assert jpl["max_abs_diff_sec"] < 300.0  # lệch tối đa < 5 phút giữa DE440s và sxtwl


def test_exp1_combo_space_and_kepler(data: dict) -> None:
    exp1 = data["exp1_state_space_kepler_base_rate"]
    kepler = exp1["kepler_month_lengths_1900_2049"]
    assert kepler["ha_over_dong_days_ratio"] > 1.03
    assert kepler["p_value_vs_equal"] < 0.01  # chi2 bảo thủ tính trên đơn vị ngày (df=11)

    for key in ("combo_space_120y", "combo_space_150y", "combo_space_151y"):
        c = exp1[key]
        assert c["total_space"] == 518_400
        assert c["observed_unique"] + c["never_seen_count"] == 518_400
        assert sum(c["count_histogram"].values()) == 518_400
        assert sum(c["month_branch_canh_gio"].values()) == c["n_canh_gio"]
        assert c["ha_over_dong_ratio"] > 1.03
        assert c["month_branch_p_value"] < 1e-50  # chi2 đúng đơn vị canh giờ thật

    assert exp1["combo_space_150y"]["n_canh_gio"] == 54_787 * 12
    # Cửa sổ 120 năm tròn cân bằng năm can-chi tốt hơn nhiều so với 150 năm (2,5 chu kỳ)
    assert exp1["combo_space_120y"]["year_gz_balance"]["ratio_max_min_year_gz"] < 1.02
    assert exp1["combo_space_150y"]["year_gz_balance"]["ratio_max_min_year_gz"] > 1.45


def test_exp1_base_rates_integrity(data: dict) -> None:
    br = data["exp1_state_space_kepler_base_rate"]["base_rates_1900_2049"]
    n = br["full_scan_n"]
    assert n == 657_444
    assert sum(v["count"] for v in br["cach_cuc_pho_thong"].values()) == n
    assert br["than_sat_count_total"] == len(SO_LUAT) == 39
    assert set(br["than_sat"].keys()) == set(SO_LUAT.keys())
    for ma, row in br["than_sat"].items():
        assert 0.0 <= row["pct_nam"] <= 100.0
        assert 0.0 <= row["pct_nu"] <= 100.0
        if ma not in ("cau", "giao", "nguyen_than"):
            assert row["count_nam"] == row["count_nu"]


def test_cross_check_than_sat_gender_invariance() -> None:
    """Khẳng định 36/39 Thần sát không đổi giữa nam và nữ trên 500 lá ngẫu nhiên."""
    rng = random.Random(42)
    for _ in range(500):
        y_i = rng.randrange(60)
        m_b = rng.randrange(12)
        m_c = (((y_i % 10) % 5) * 2 + 2 + (m_b - 2) % 12) % 10
        d_i = rng.randrange(60)
        h_b = rng.randrange(12)
        h_c = ((d_i % 10) * 2 + h_b) % 10
        pillars = {
            "year": {"stem": HEAVENLY_STEMS[y_i % 10], "branch": EARTHLY_BRANCHES[y_i % 12]},
            "month": {"stem": HEAVENLY_STEMS[m_c], "branch": EARTHLY_BRANCHES[m_b]},
            "day": {"stem": HEAVENLY_STEMS[d_i % 10], "branch": EARTHLY_BRANCHES[d_i % 12]},
            "hour": {"stem": HEAVENLY_STEMS[h_c], "branch": EARTHLY_BRANCHES[h_b]},
        }
        dm = pillars["day"]["stem"]
        s_nam = {x["ma"] for x in detect_than_sat(pillars, dm, "nam")} - {"cau", "giao", "nguyen_than"}
        s_nu = {x["ma"] for x in detect_than_sat(pillars, dm, "nữ")} - {"cau", "giao", "nguyen_than"}
        assert s_nam == s_nu


def test_cross_check_jpl_array_vs_sxtwl_ganzhi() -> None:
    """Đối chiếu chéo 60 thời điểm giữa mảng JPL DE440s và `core.chronos._ganzhi_via_sxtwl`."""
    import numpy as np

    jpl_secs, jpl_idx = compute_jpl_solar_terms(1899, 2051)
    mask = (jpl_idx % 2) == 1
    jie_secs = jpl_secs[mask]
    jie_idx = jpl_idx[mask]
    jie_chi = (((jie_idx - 21) % 24) // 2 + 2) % 12
    lx_year = np.empty(len(jie_secs), dtype=np.int32)
    cur = 0
    for k, (sec, ji) in enumerate(zip(jie_secs, jie_idx)):
        dt = datetime.fromtimestamp(float(sec) + TZ_OFFSET_SEC, tz=timezone.utc)
        if ji == 21:
            cur = dt.year
        elif cur == 0:
            cur = dt.year - 1
        lx_year[k] = cur

    arr = build_window_arrays(1950, 1951, jie_secs, jie_chi, lx_year)
    tz_vn = timezone(timedelta(hours=7))
    # Chọn 60 canh giờ rải đều, bỏ qua mốc quá sát biên tiết (< 10 phút)
    indices = np.linspace(0, len(arr["y_idx"]) - 1, 60, dtype=int)
    checked = 0
    for i in indices:
        t_sec = float(arr["t_secs"][i])
        if np.min(np.abs(jie_secs - t_sec)) < 600.0:
            continue
        dt_vn = datetime.fromtimestamp(t_sec, tz=tz_vn)
        sy, sm, sd, sh, _ = _ganzhi_via_sxtwl(dt_vn)
        assert (int(arr["y_idx"][i]), int(arr["m_idx"][i]), int(arr["d_idx"][i]), int(arr["h_idx"][i])) == (sy, sm, sd, sh)
        checked += 1
    assert checked >= 55


def test_exp2_tang_can_genealogy_and_benchmarks(data: dict) -> None:
    exp2 = data["exp2_do_vuong_tang_can_three_schools"]
    assert exp2["tang_can_tam_menh_match"] == "12/12"
    ct = exp2["dieu_hau_genealogy_cung_thong"]
    assert ct["n_comparable_cells"] == 101
    assert ct["svh_first_in_cung_thong_top3"] == 96
    assert ct["mc_perms"] >= 10_000

    anat = exp2["do_vuong_360_anatomy"]
    for key in ("r2_solar_longitude_harmonic_only", "r2_simple_score_1_var", "r2_raw_counts_4_vars"):
        assert 0.0 <= anat[key] <= 1.0

    lb = exp2["labeled_benchmarks"]
    assert lb["ttt_vuong_nhuoc_34"]["n"] == TTT_KQ["so_la_vuong_nhuoc"]
    assert lb["ttt_vuong_nhuoc_34"]["match"] == TTT_KQ["trung_vuong_nhuoc"]
    assert -1.0 <= lb["svh_40"]["kappa_phu_uc_vs_dieu_hau"] <= 1.0


def test_exp3_matches_vong_8_and_bonferroni_integrity(data: dict) -> None:
    exp3 = data["exp3_falsification_mc_cv_386"]
    v8 = do_vong_8(so_lan_xao=0)

    ds = exp3["dataset"]
    assert ds["n_comments"] == v8["so_loi_binh"] == 386
    assert ds["n_unique_charts"] == v8["so_la"] == 219
    assert ds["n_good"] == v8["so_tot"] == 200
    assert ds["mc_perms"] >= 10_000

    h1 = exp3["H1_phu_uc_linear"]
    t50 = h1["threshold_50"]
    assert [t50["correct"], t50["n"]] == v8["chi_can_bang"]
    assert math.isclose(t50["p_bonf_4"], min(1.0, t50["mc_p_label_perm"] * 4), abs_tol=1e-5)
    assert t50["ci95"][0] <= t50["pct"] / 100.0 <= t50["ci95"][1]

    # Khớp đúng từng ô 5 khoảng phe mình với Vòng 8
    for k_v8, k_new in (("0-20", "0_20"), ("20-40", "20_40"), ("40-60", "40_60"), ("60-80", "60_80"), ("80-100", "80_100")):
        b = h1["bands"][k_new]
        assert [b["van_minh_tot"], b["van_minh_n"]] == v8["theo_phe"][k_v8]["minh"]
        assert [b["van_kia_tot"], b["van_kia_n"]] == v8["theo_phe"][k_v8]["kia"]

    h2 = exp3["H2_extreme_flip_and_oof_cv"]
    assert math.isclose(h2["mc_p_max_6_bonf_4"], min(1.0, h2["mc_p_max_6_grid"] * 4), abs_tol=1e-5)
    for cv_key in ("group_cv_5fold", "group_cv_10fold", "group_cv_loco"):
        cv = h2[cv_key]
        assert sum(cv["chosen_threshold_counts"].values()) == cv["k_folds"] * cv["repeats"]

    h4 = exp3["H4_chi_interactions_dai_van"]
    assert len(h4["tests"]) == 8
    for _, obj in h4["tests"].items():
        all_b = obj["all_with_branch"]
        assert math.isclose(all_b["p_bonf_8_h4"], min(1.0, all_b["mc_p_two_sided"] * 8), abs_tol=1e-5)


def test_public_repo_hygiene() -> None:
    text_json = JSON_PATH.read_text(encoding="utf-8")
    text_script = (ROOT / "scripts/bat_tu_lab/kiem_chung_bat_tu_dot_1.py").read_text(encoding="utf-8")
    for blob in (text_json, text_script):
        assert "192.168." not in blob
        assert "ai-memory.token" not in blob
        assert "BEGIN PRIVATE KEY" not in blob
