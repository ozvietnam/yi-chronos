"""Kiểm thử Đợt 430: Chuyên khảo 86 — Kiểm định đa biến `holistic_verifier` trên `N = 600` Wikidata."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-430-n600-holistic.json"
DOC_MD = ROOT / "docs" / "nghien-cuu-tu-vi" / "86-KIEM-DINH-DA-BIEN-HOLISTIC-N600-WIKIDATA.md"
SCRIPT_PY = ROOT / "scripts" / "tu_vi_lab" / "kiem_chung_dot_430_n600_holistic.py"


def test_dot430_data_integrity_and_honest_null():
    d = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    assert d["schema_version"] == "tu_vi_dot430_n600_holistic.v1"
    assert d["zero_llm"] is True and d["zero_pii"] is True
    assert d["seed"] == 20270102 and d["mc_perms"] == 20000

    cm = d["cohort_meta"]
    assert cm["n_total"] == 600
    assert cm["n_quan_chinh_khoa"] == 300 and cm["n_van_nghe"] == 300
    assert cm["disjoint_from_cohort_100"] is True
    assert cm["excludes_jan1_placeholders"] is True

    m1 = d["m1_anti_barnum_jaccard"]
    assert m1["structural_signature"]["n_pairs"] == 179700
    assert m1["tier1_plain_text_words"]["n_pairs"] == 179700
    assert 0.0 <= m1["structural_signature"]["mean_jaccard"] <= 1.0
    assert 0.0 <= m1["tier1_plain_text_words"]["mean_jaccard"] <= 1.0

    m2 = d["m2_base_rate"]
    assert sum(m2["mode_counts"].values()) == 600
    assert sum(m2["primary_style_counts"].values()) == 600
    assert abs(sum(m2["axes_mean_pct"].values()) - 100.0) <= 0.05

    m3 = d["m3_domain_permutation_fdr"]
    assert len(m3["results"]) == 7
    assert m3["any_sig_fdr_005"] is False
    for r in m3["results"]:
        assert 0.0 <= r["auroc"] <= 1.0
        assert 0.0 < r["perm_p_two_sided"] <= 1.0
        assert 0.0 < r["bh_fdr_q"] <= 1.0
        assert r["sig_fdr_005"] is False

    m4 = d["m4_hour_uncertainty_sweep"]
    assert m4["n_charts_swept"] == 7200
    assert len(m4["thanh_auroc_by_hour"]) == 12
    assert len(m4["axis_auroc_by_hour"]) == 12
    assert m4["thanh_auroc_min"] <= m4["thanh_auroc_mean"] <= m4["thanh_auroc_max"]


def test_dot430_doc_matches_json_and_script_exists():
    assert SCRIPT_PY.is_file()
    txt = DOC_MD.read_text(encoding="utf-8")
    d = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    for needle in (
        "0,2676",
        "0,6754",
        "0,4903",
        "0,4451",
        "0,076046",
        "0,532323",
        "0,5006",
        "100,0%",
        "16/600",
        "7.200",
    ):
        assert needle in txt, f"Missing {needle} in monograph 86"
    assert d["m4_hour_uncertainty_sweep"]["primary_style_flips_pct"] == 100.0
    assert d["m2_base_rate"]["primary_style_counts"]["Thực tế & kỷ luật"] == 16
