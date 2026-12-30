"""Kiểm thử tái lập Đợt 146 (Chuyên khảo 63): case_matcher, highlights & cung_sao_mapping."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-146-case-highlights-mapping.json"
DOC_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "63-KIEM-TOAN-CASE-MATCHER-HIGHLIGHTS-VA-CUNG-SAO-MAPPING.md"


def test_dot_146_json_invariants() -> None:
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    cm = d["case_matcher"]
    assert cm["total_charts"] == 518400
    assert cm["any_match_count"] == 133632
    assert sum(cm["multi_match_distribution"].values()) == 518400
    assert cm["pattern_match_counts"]["tu_phu_dan"]["count"] == 4320
    assert cm["pattern_match_counts"]["tu_pha_thin_tuat"]["count"] == 7200
    assert cm["pattern_match_counts"]["khong_tu_thien_di"]["count"] == 86400
    assert cm["pattern_match_counts"]["tu_lo_dung_manh"]["count"] == 43200
    # Đối chiếu chéo số lá Tử Lộ hội Tướng Quân ở hai vòng đếm độc lập
    tl = cm["tu_lo_exact_audit"]
    assert cm["pattern_match_counts"]["tu_lo_dung_manh"]["score_distribution"]["7"] == tl["liem_tai_menh_hoi_tq"]
    assert tl["liem_tai_menh_hoi_tq"] == 14400
    assert tl["liem_mv_hoi_tq"] == 7056

    hl = d["highlights"]
    assert hl["total_charts"] == 518400
    assert hl["gender_invariant_verified"] is True
    assert hl["cat_tinh_unreachable_in_input"] == ["thien_quy"]
    assert hl["sat_tinh_unreachable_in_input"] == []
    assert hl["rates"]["cung_ruc_ge_2"]["count"] == 518400
    assert hl["rates"]["cung_nang_ge_2"]["count"] == 484194
    assert hl["rates"]["bat_ky_di_cach_menh"]["count"] == 308040
    assert hl["rates"]["menh_than_dong_cung"]["count"] == 86400
    assert hl["rates"]["khong_hoac_kiep_tai_menh"]["count"] == 79200
    assert sum(hl["max_cat_per_palace_dist"].values()) == 518400
    assert sum(hl["max_sat_per_palace_dist"].values()) == 518400

    mp = d["cung_sao_mapping"]
    if mp["available"]:
        assert mp["grid_168_coverage_all"] == 168
        assert mp["grid_168_coverage_strong"] == 168
        assert mp["tagged_atoms"] + mp["untagged_atoms"] == mp["total_candidate_rows"]
        assert mp["strong_atoms"] + mp["weak_atoms"] == mp["tagged_atoms"]


def test_dot_146_monograph_exists_and_clean() -> None:
    text = DOC_PATH.read_text(encoding="utf-8")
    for token in ("133.632", "7.056", "86.400", "518.400", "484.194", "thien_quy", "168 / 168"):
        assert token in text
    assert "/Users/" not in text
