"""Kiểm thử Đợt 5 (`TN14–TN15`): khóa chặt số liệu so-lieu-dot-5.json & báo cáo 05."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "so-lieu-dot-5.json"
REPORT_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "05-GIAI-PHAU-THUC-CHUNG-BAT-TU-HA-LAC-VA-QUY-DAO-384-HAO.md"


def _load() -> dict:
    assert JSON_PATH.exists(), f"Missing {JSON_PATH}"
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def test_dot5_meta_and_privacy_guard() -> None:
    d = _load()
    assert d["meta"]["batch"] == "dot-5"
    assert d["meta"]["seed"] == 20270101
    assert d["meta"]["mc_perms"] == 20_000
    t15 = d["tn15_ha_lac_falsification_100"]
    assert t15["all_deceased_le_2015"] is True
    assert t15["n_cohort"] == 100
    vn = t15["deceased_danh_si_viet_nam"]
    assert {r["id"] for r in vn} == {"tan_da", "nguyen_hien_le", "to_hoai"}
    assert all(r["nam_mat"] <= 2015 for r in vn)


def test_tn14_parity_theorem_and_code_audit() -> None:
    t14 = _load()["tn14_ha_lac_anatomy"]
    assert t14["n_charts"] == 20_000
    dia = t14["dia_reduced_rates"]
    assert dia["5"] == 0.0 and dia["7"] == 0.0 and dia["9"] == 0.0
    h64 = t14["hexagram_64_distribution"]
    assert h64["n_observed_of_64"] == 60
    assert h64["missing_hexagrams"] == ["Cách", "Khuê", "Ly", "Đoài"]
    assert h64["max_over_min_ratio"] == 14.62
    assert t14["state_384_distribution"]["n_missing_of_384"] == 24

    audit = t14["code_discrepancy_audit"]
    assert audit["tc9_hardcoded_zero"] is True
    assert audit["tc7_always_missing_nap_am"] is True
    assert audit["tc10_docstring_vs_code_bug"] is True
    assert audit["hao_dang_vi_count"] == 17
    assert audit["tc3_missing_count"] == 372
    mhc = t14["menh_hop_cach_base_rates"]
    assert mhc["grades"]["khanh_tuong"] == 0.0
    assert mhc["criteria"]["tc7_hanh_menh"]["pos_rate"] == 0.0
    assert mhc["tc7_lab_fixed_control"]["tc7_pos_rate_when_fixed"] > 0.40


def test_tn15_falsification_and_report_consistency() -> None:
    t15 = _load()["tn15_ha_lac_falsification_100"]
    assert t15["bonf_m"] == 5
    assert t15["hl5_ridge_loocv_m_hl"]["loocv_auroc"] == 0.496
    assert 0.0 <= t15["hl4_domain_van_nghe_vs_quan_chinh_khoa"]["auroc_mhc"] <= 1.0
    for k in ("hl1_menh_hop_cach_vs_bg", "hl2_van_nam_within_person", "hl3_cross_person_swap_100x100",
              "hl4_domain_van_nghe_vs_quan_chinh_khoa", "hl5_ridge_loocv_m_hl"):
        assert "CHƯA BÁC BỎ" in t15[k]["verdict"]

    rep = REPORT_PATH.read_text(encoding="utf-8")
    for token in (
        "14.62×", "5.6726", "0.3582", "Cách", "Khuê", "Ly", "Đoài",
        "42.69%", "66.37%", "0.4960", "0.5530", "tan_da", "nguyen_hien_le", "to_hoai",
    ):
        assert token in rep, f"Report 05 missing verified metric {token!r}"
