"""Kiểm thử toàn vẹn số liệu và bất biến khoa học cho Đợt 3 (`TN8–TN11`, yi-bat-tu)."""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

import numpy as np
import pytest

from engine.bat_tu.compatibility import NAP_AM_MAP
from engine.bat_tu.constants import EARTHLY_BRANCHES, HEAVENLY_STEMS
from engine.bat_tu.lay_cung import nap_am
pytest.importorskip("scipy")

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_2 import HISTORICAL_COHORT_40, _auroc  # noqa: E402
from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_3 import (  # noqa: E402
    ADDITIONAL_COHORT_60,
    NAP_AM_RING,
    TUVI_CUC_MAP,
    _canon_pair,
    _check_4pair_rules,
    _ridge_hat_loocv_accuracy_auroc,
)

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "so-lieu-dot-3.json"
REPORT_PATH = (
    ROOT
    / "docs"
    / "nghien-cuu-bat-tu"
    / "03-PHAP-Y-VAN-BAN-THAC-THONG-TIN-VA-TONG-KET-SU-MENH-11-THI-NGHIEM.md"
)


@pytest.fixture(scope="module")
def data3() -> dict:
    assert JSON_PATH.exists(), f"Thiếu {JSON_PATH}"
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def test_metadata_and_runtime(data3: dict) -> None:
    meta = data3["metadata"]
    assert meta["project"] == "yi-bat-tu"
    assert meta["seed"] == 20261230
    assert meta["mc_perms"] == 20000
    assert meta["bonferroni_global_alpha"] == 0.01
    assert 0.0 < meta["runtime_sec"] < 90.0


def test_tn8a_nap_am_60_bijection_and_zero_bit_aux(data3: dict) -> None:
    tn8a = data3["tn8_text_forensics_and_school_switches"]["tn8a_nap_am_and_aux_pillars"]
    assert tn8a["pairs_checked"] == 60
    assert tn8a["mismatches_lay_cung"] == 0
    assert tn8a["mismatches_compatibility"] == 0
    assert tn8a["tuvi_cuc_bijection_ok"] is True
    assert set(tn8a["counts_per_element"].values()) == {12}
    assert tn8a["H_thai_nguyen_given_4p_bits"] == 0.0
    assert tn8a["H_cung_menh_given_4p_bits"] == 0.0
    assert tn8a["thai_nguyen_ambiguous_keys"] == 0
    assert tn8a["cung_menh_ambiguous_keys"] == 0

    # Độc lập kiểm lại công thức vòng đóng trên cả 60 cặp
    checked = 0
    for c_idx, s in enumerate(HEAVENLY_STEMS):
        for z_idx, b in enumerate(EARTHLY_BRANCHES):
            if (c_idx - z_idx) % 2 != 0:
                continue
            el = NAP_AM_RING[((c_idx // 2) + ((z_idx // 2) % 3)) % 5]
            assert nap_am(s, b)["hanh"] == el
            assert NAP_AM_MAP[(s, b)] == el
            assert el in TUVI_CUC_MAP
            checked += 1
    assert checked == 60
    assert len(set(TUVI_CUC_MAP.values())) == 5


def test_tn8b_errata_overlap_and_genuine_violations(data3: dict) -> None:
    tn8b = data3["tn8_text_forensics_and_school_switches"]["tn8b_book_errata_and_copy_forensics"]
    err = tn8b["errata_tally"]
    assert err["total_documented_errata"] == 40
    assert err["than_sat_SAO_DA_GO"] == 9
    assert err["total_including_removed_stars"] == 49

    ov = tn8b["chart_overlap_matrix"]
    assert ov["TTT_json_219__vs__SVH_engine_61"]["intersection"] == 0
    assert ov["TTT_json_219__vs__trich-thien-tuy-binh-chu-nham-thiet-tieu"]["intersection"] >= 140

    # Mọi mẫu violation_samples phải thật sự vi phạm 60 Hoa Giáp / Ngũ Hổ / Ngũ Thử
    for bname, binfo in tn8b["books"].items():
        assert binfo["violation_lines"] >= len(binfo["violation_samples"]), bname
        for sample in binfo["violation_samples"]:
            parts = [_canon_pair(p) for p in sample["chart"].split("|")]
            assert all(x is not None for x in parts)
            chk = _check_4pair_rules(parts)  # type: ignore[arg-type]
            assert not chk["valid_forward"] and not chk["valid_reversed"], f"{bname}: {sample}"
            assert chk["valid_60"] == sample["valid_60"]
            assert chk["ngu_ho_ok"] == sample["ngu_ho_ok"]
            assert chk["ngu_thu_ok"] == sample["ngu_thu_ok"]


def test_tn8c_school_switch_blast_radius_bounds(data3: dict) -> None:
    tn8c = data3["tn8_text_forensics_and_school_switches"]["tn8c_six_school_switch_blast_radius"]
    assert tn8c["n_charts"] == 10000
    assert tn8c["n_nam"] == 5000 and tn8c["n_nu"] == 5000
    assert 0 < tn8c["truong_sinh_can_am"]["strict_sign_reversal_pct_among_yin"] <= 100
    assert 0 < tn8c["thien_at_can_canh"]["presence_flip_pct_among_canh"] <= 100
    assert 0 < tn8c["hinh_hai_drop"]["has_hinh_or_hai_pct"] <= 100
    assert 0 < tn8c["sao_cha_thien_tai_vs_an"]["presence_flip_pct"] <= 100
    assert 0 < tn8c["sao_con_la_nam_quan_sat_vs_thuc_thuong"]["exposed_stem_flip_pct"] <= 100
    assert 0 < tn8c["sao_chong_la_nu_quan_sat_vs_dung_than"]["element_mismatch_pct"] <= 100


def test_tn9a_shannon_monotonicity_and_ha_lac_3_of_3(data3: dict) -> None:
    tn9a = data3["tn9_shannon_tfidf_ha_lac_compatibility"]["tn9a_shannon_cascade_and_ha_lac_bridge"]
    assert tn9a["theoretical_max_bits"] > tn9a["L0_full_4p"]["bits"] > tn9a["L1_full_dm_month"]["bits"]
    casc = tn9a["sample_20k_cascade"]
    assert (
        casc["L0_sample"]["bits"]
        > casc["L3_core_5x2x10x5x5"]["bits"]
        > casc["L2_dm_month_cach"]["bits"]
        > casc["L1_dm_month"]["bits"]
        > casc["L4_dung_than_5"]["bits"]
    )
    assert tn9a["L1_full_dm_month"]["bits"] > casc["L4_dung_than_5"]["bits"]
    assert 80.0 < casc["info_loss_pct_L0_full_to_L4"] < 95.0

    hl = tn9a["ha_lac_bridge_1500"]
    assert hl["deceased_figures_check"]["matched"] == 3
    assert hl["deceased_figures_check"]["total"] == 3
    ids_ok = {x["id"] for x in hl["deceased_figures_check"]["items"] if x["all_match"]}
    assert ids_ok == {"tan_da", "nguyen_hien_le", "to_hoai"}
    assert hl["base_rates"]["at_least_1_of_3"]["pct"] >= 90.0


def test_tn9b_tfidf_and_tn9c_compatibility_sums(data3: dict) -> None:
    tn9b = data3["tn9_shannon_tfidf_ha_lac_compatibility"]["tn9b_tfidf_loocv_so_doi_song"]
    for key in ("task1_muc_11_raw", "task1_muc_11_masked", "task2_loai_3_raw", "task2_loai_3_masked"):
        assert tn9b[key]["n_docs"] == 249
        assert tn9b[key]["p_value"] < 0.001
        assert tn9b[key]["loocv_acc"] > tn9b[key]["majority_baseline_acc"]

    tn9c = data3["tn9_shannon_tfidf_ha_lac_compatibility"]["tn9c_compatibility_audit"]
    assert tn9c["n_pairs"] == 10000
    assert tn9c["max_score_decomp_error"] == 0.0
    lbl_sum = sum(tn9c["label_base_rates_pct"].values())
    assert abs(lbl_sum - 100.0) <= 0.02
    cov_sum = sum(v["exact_cov_share_pct"] for v in tn9c["variance_contribution"].values())
    assert abs(cov_sum - 100.0) <= 0.05


def test_tn10_segmentation_additivity_and_bonferroni(data3: dict) -> None:
    tn10 = data3["tn10_ttt_confounder_and_extra_rules"]
    assert tn10["bonferroni_m"] == 5
    assert tn10["bonferroni_alpha"] == 0.002

    p1 = tn10["P1_segmentation_artifact"]
    s1, s2, sp = p1["single_branch"], p1["multi_branch"], p1["pooled_all_branch_353"]
    assert s1["n"] == 283 and s2["n"] == 70 and sp["n"] == 353
    assert s1["n"] + s2["n"] == sp["n"]
    assert s1["xung_good"] + s2["xung_good"] == sp["xung_good"] == 18
    assert s1["xung_n"] + s2["xung_n"] == sp["xung_n"] == 48
    assert s2["xung_rate"] == 0.8
    assert s2["xung_rate"] > s1["xung_rate"]

    for key in ("P1_segmentation_artifact", "P2_second_author_corpus", "H5_cai_dau_tiet_cuoc", "H6_chu_bi_chan", "H7_suc_dung_than"):
        sec = tn10[key]
        expected_bonf = min(1.0, round(sec["p_raw"] * 5, 6))
        assert abs(sec["p_bonf_5"] - expected_bonf) <= 2e-5, f"{key}: {sec['p_bonf_5']} vs {expected_bonf}"


def test_tn11_cohort_100_hat_matrix_parity_and_ledger(data3: dict) -> None:
    cohort_100 = tuple(HISTORICAL_COHORT_40) + tuple(ADDITIONAL_COHORT_60)
    assert cohort_100[:40] == tuple(HISTORICAL_COHORT_40)
    assert len(cohort_100) == 100
    assert len({r[0] for r in cohort_100}) == 100
    assert sum(1 for r in cohort_100 if r[5] == "van_nghe") == 50
    assert sum(1 for r in cohort_100 if r[5] == "quan_chinh_khoa") == 50
    for cid, _, b_iso, _, _, _, d_yr, pk_yr, ad_yr in cohort_100:
        b_yr = date.fromisoformat(b_iso).year
        assert d_yr <= 2015, cid
        assert pk_yr != ad_yr, cid
        assert 17 <= (pk_yr - b_yr) < (d_yr - b_yr), cid
        assert 17 <= (ad_yr - b_yr) < (d_yr - b_yr), cid

    # Đối chiếu exact parity giữa Ridge Hat Matrix và vòng lặp rời từng mẫu 100 lần
    rng = np.random.default_rng(12345)
    X = rng.normal(size=(100, 25))
    y = np.array([1] * 50 + [0] * 50, dtype=np.int32)
    lam = 10.0
    acc_hat, auc_hat = _ridge_hat_loocv_accuracy_auroc(X, y, lam=lam)
    preds = np.zeros(100, dtype=np.float64)
    P = np.eye(26, dtype=np.float64) * lam
    P[0, 0] = 0.0
    for i in range(100):
        mask = np.arange(100) != i
        Xtr = np.hstack([np.ones((99, 1), dtype=np.float64), X[mask]])
        beta = np.linalg.solve(Xtr.T @ Xtr + P, Xtr.T @ y[mask].astype(np.float64))
        preds[i] = float(np.hstack([[1.0], X[i]]) @ beta)
    acc_loop = float(np.mean((preds >= 0.5).astype(np.int32) == y))
    auc_loop = _auroc(y, preds)
    assert abs(acc_hat - acc_loop) < 1e-10
    assert abs(auc_hat - auc_loop) < 1e-10

    ledger = data3["tn11_historical_blind_100_and_grand_ledger"]["tn11b_grand_ledger_11_experiments"]
    assert [row["id"] for row in ledger] == [f"TN{i}" for i in range(1, 12)]


def test_report_03_number_parity_and_public_hygiene(data3: dict) -> None:
    assert REPORT_PATH.exists(), f"Thiếu {REPORT_PATH}"
    txt = REPORT_PATH.read_text(encoding="utf-8")

    # Đối chiếu các số cốt lõi (dạng dấu phẩy tiếng Việt)
    required_tokens = [
        "18,6912",
        "87,604%",
        "55,93%",
        "26,0%",
        "29,93%",
        "0,6212",
        "20,49",
        "93,067%",
        "17,7%",
        "47,35%",
        "74,286%",
        "0,000052",
        "0/6",
        "BÁC BỎ",
    ]
    for tok in required_tokens:
        assert tok in txt, f"Báo cáo thiếu số liệu đối chiếu: {tok}"

    # Vệ sinh kho công khai: cấm rò IP nội bộ, khóa bí mật, đường dẫn .env
    assert "192.168." not in txt
    assert not re.search(r"sk-[A-Za-z0-9]{16,}", txt)
    assert "oz-secrets.env" not in txt
    assert "9router.env" not in txt
