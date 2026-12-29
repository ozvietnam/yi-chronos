"""Kiểm thử tái lập Đợt 6 (TN20–TN22) — Viện Tử Vi Thực Chứng (yi-tu-vi)."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.tu_vi_lab import kiem_chung_dot_6 as d6

ROOT = Path(__file__).resolve().parents[2]
SO_LIEU = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-6.json"
COHORT_600 = ROOT / "docs" / "nghien-cuu-tu-vi" / "cohort-lich-su-600-wikidata.json"
DI_BAN_101 = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-di-ban-toan-thu-101.json"


def _load_report() -> dict:
    assert SO_LIEU.exists(), "Chưa có so-lieu-dot-6.json — chạy kiem_chung_dot_6.py trước."
    return json.loads(SO_LIEU.read_text(encoding="utf-8"))


def test_tn20_cohort_600_integrity_and_double_balance():
    cohort = json.loads(COHORT_600.read_text(encoding="utf-8"))
    people = cohort["people"]
    assert len(people) >= 530
    assert len({p["qid"] for p in people}) == len(people)
    assert max(p["death_year"] for p in people) <= 2020
    assert all(not p["birth_date"].endswith("-01-01") for p in people)

    rep = _load_report()["tn20"]
    cs = rep["cohort_summary"]
    assert cs["disjoint_from_cohort_100"] is True
    assert cs["n_van_nghe"] == 300 and cs["n_quan_chinh_khoa"] == 300
    assert cs["balance_mod10_van_nghe"] == [30] * 10
    assert cs["balance_mod10_quan_chinh"] == [30] * 10
    assert cs["chi2_mod10_p"]["van_nghe"] == 1.0
    assert cs["chi2_mod10_p"]["quan_chinh"] == 1.0
    assert cs["chi2_era_p"]["van_nghe"] == 1.0
    assert cs["chi2_era_p"]["quan_chinh"] == 1.0


def test_tn20_power_and_20k_perm_plus_pillar_ablation():
    rep = _load_report()["tn20"]
    assert rep["mc_perms"] == 20_000
    assert rep["bonferroni_m"] == 6
    assert rep["bonferroni_alpha"] == 0.001667
    assert rep["statistical_power_adr0002"]["mde_auroc_n600_bonf6_80pct"] <= 0.60

    tests_6 = rep["tests_6"]
    for key in (
        "L1_domain_classic_tu_vi",
        "L3_van_han_trung_chau_peak_vs_death",
        "L4_ham_so_han_115_prefix_peak_vs_death",
        "L4_ham_so_han_122_fixed_peak_vs_death",
        "L5_loocv_ridge_tu_vi_25d",
        "L6_loocv_ridge_song_phai_50d",
    ):
        assert key in tests_6
        assert 0.0 <= tests_6[key]["p_bonf_6"] <= 1.0
        assert tests_6[key]["verdict"] in ("ĐẠT", "BÁC BỎ")

    ab = rep["pillar_ablation"]
    for key in ("bt_25d_local", "tv_25d", "song_phai_50d", "year_10", "month_10", "day_10"):
        assert 0.0 <= ab[key]["loocv_auroc"] <= 1.0
    # Xác nhận đã triệt tiêu bẫy chọn mẫu Can năm (mod 10 cân bằng tuyệt đối)
    assert ab["year_stem_kim_thuy_vs_moc_hoa"]["fisher_p_two_sided"] > 0.05


def test_tn21_ham_so_han_122_and_30094_30055_proofs():
    rep = _load_report()["tn21"]["ham_so_han_122_audit"]
    assert rep["total_rules"] == 122
    assert rep["classes_scanned_day15"] == 17_280
    assert rep["all_122_satisfiable"] is True
    assert rep["rule_30055_exhaustive_720_states"]["states_checked"] == 720
    assert rep["rule_30055_exhaustive_720_states"]["hits"] > 0
    assert rep["rule_30094_dead_branch_1_proof_144"]["states_checked"] == 144
    assert rep["rule_30094_dead_branch_1_proof_144"]["hits"] == 0
    assert rep["rule_30094_dead_branch_1_proof_144"]["max_subset_size"] == 3

    hs_raw = json.loads((ROOT / "data" / "tu_vi" / "ham_so_han.json").read_text(encoding="utf-8"))
    r30094 = next(r for r in hs_raw["y"] if r["ma"] == 30094)
    assert "hoi:hong_loan,ta_phu,huu_bat,thien_rieu" not in r30094["khi"]

    # Trước vs sau cho đủ 7 mã
    by_ma = {r["ma"]: r for r in rep["seven_target_before_vs_after"]}
    assert set(by_ma) == {30008, 30009, 30046, 30084, 30089, 30094, 30117}
    for ma in (30008, 30009, 30046, 30084, 30089, 30094):
        assert by_ma[ma]["pre_m5_hits_17280"] == 0
        assert by_ma[ma]["cur_total_hits_17280"] > 0
    assert by_ma[30117]["pre_m5_hits_17280"] > 0 and by_ma[30117]["cur_total_hits_17280"] > 0


def test_tn21_di_ban_toan_thu_101_ledger():
    ledger = json.loads(DI_BAN_101.read_text(encoding="utf-8"))
    assert ledger["meta"]["total_variants"] == 101
    assert ledger["meta"]["quyen_1_count"] == 28
    assert ledger["meta"]["quyen_2_count"] == 73
    assert len(ledger["entries"]) == 101
    assert sum(ledger["meta"]["category_counts"].values()) == 101
    assert ledger["meta"]["polarity_reversal_count"] == len(ledger["polarity_reversals"])
    assert ledger["meta"]["polarity_reversal_count"] >= 7


def test_tn22_hop_hon_10000_and_cdk_cleanup():
    rep = _load_report()["tn22"]
    hh = rep["hop_hon_10000_after_fix"]
    assert hh["n_pairs"] == 10_000
    assert hh["before_dual_barnum_rate"] == 0.9592
    assert hh["after_dual_barnum_rate"] < 0.40
    assert hh["ha_lac_std"] > 5.0
    assert hh["pearson_r_vs_diem_tong"]["ha_lac"] > 0.10

    cdk = rep["cdk_cung_analyzer_cleanup"]
    assert cdk["unused_datetime_import_in_compute_luu_nien_years"] is False
    assert cdk["solar_year_diff_remaining"] is False
    assert cdk["pre_tet_1990_01_20_age_38_in_tong_doan_and_dai_han"] is True
    assert d6.SEED == 20261231 and d6.MC_PERMS == 20_000
