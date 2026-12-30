"""Kiểm thử Đợt 23: tái lập số liệu kiểm toán `case_studies.json`,
`mieu_vuong_ham.py`, `palace_weights.json`, `cdk_cach_cuc_matcher.py`,
`rectification_rules.json` và `y_tra_lai_toan_thu.json`.
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.case_matcher import match_cases
from engine.tu_vi.mieu_vuong_ham import chart_strength

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-23-case-mvh-cdk.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "18-KIEM-TOAN-CASE-STUDIES-MVH-CDK-Y-TRA-LAI.md"
SCRIPT_PATH = ROOT / "scripts" / "tu_vi_lab" / "kiem_chung_dot_23_case_mvh_cdk.py"


def test_dot_23_artifact_and_live_invariants() -> None:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert data["batch"] == "dot_23"

    # Không rò rỉ đường dẫn máy cá nhân trong script công khai
    script_txt = SCRIPT_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in script_txt

    cs = data["case_studies"]
    assert cs["total_charts_swept"] == 43_200
    assert cs["pattern_count"] == 4
    assert "Tả Phụ" in cs["missing_star_keys"]["tu_phu_dan"]["missing_supporting_in_chinh_phu_sat"]
    assert "Tướng Quân" in cs["missing_star_keys"]["tu_lo_dung_manh"]["in_bac_si_belt"]
    assert cs["pattern_rates"]["tu_lo_dung_manh"]["support_hits"] == 0
    assert set(cs["tu_pha_co_palace_branches"]) == {"Sửu", "Mùi"}
    assert cs["tu_pha_sweep_menh_branches"] == {"Mùi": 312, "Sửu": 288}
    assert cs["pattern_rates"]["khong_tu_thien_di"]["rate_pct"] >= 16.0

    # Kiểm thử sống trực tiếp trên engine
    tl = cast_la_so(lunar_month=9, lunar_day=9, hour_branch="Dần", year_stem="Quý", year_branch="Sửu", gender="nam")
    assert tl["cuc"] == 3 and tl["cuc_name"] == "Mộc Tam Cục"
    assert tl["chinh_tinh"]["Liêm Trinh"] == tl["bac_si_belt"]["Tướng Quân"] == 8
    kt = cast_la_so(lunar_month=11, lunar_day=1, hour_branch="Tý", year_stem="Canh", year_branch="Tuất", gender="nam")
    assert kt["cuc"] == 6
    assert any(m["pattern_id"] == "khong_tu_thien_di" for m in match_cases(kt)["matches"])
    # Khóa xác nhận mieu_vuong_ham không bao giờ xuống dưới -4 (ngưỡng "rất yếu" < -15 bất khả thi)
    assert chart_strength(tl)["total_score"] >= -4
    assert chart_strength(kt)["total_score"] <= 45

    mvh = cs["mvh_and_palace_weights"]
    assert mvh["raw_score_range"] == [-4, 45]
    assert mvh["verdict_counts"]["rất yếu"]["count"] == 0
    assert mvh["impossible_rat_yeu_threshold_lt_minus_15"] is True
    assert mvh["positive_skew_vuong_plus_rat_vuong_pct"] > 50.0

    pw = data["palace_weights_meta"]
    assert pw["claimed_tier_count_in_note"] == 7
    assert pw["actual_tier_count"] == 6
    assert pw["palace_count_covered"] == 12
    assert pw["still_below_neutral_1_0"] is True

    cdk = data["cdk_cach_cuc"]
    assert cdk["total_configs_swept"] == 8_640
    assert cdk["gender_changes_stars"] is False
    assert cdk["gender_diffs_across_all_8640"] == 0
    assert cdk["cach_cuc_rates"]["xa_nhap_long_cung"]["hits"] == 60
    assert cdk["xa_nhap_long_cung_month_hour_pairs"] == [[1, "Mão"]]
    assert cdk["unmapped_cdk_keys"] == []
    assert cdk["mapped_targets_missing_in_nhap_cot"] == []

    ry = data["rectification_and_y_tra_lai"]
    assert ry["rectification_method_1_bijection"] is True
    assert ry["rectification_method_2_bijection"] is True
    yt = ry["y_tra_lai_toan_thu"]
    assert yt["json_entry_count"] == 555
    if yt["db_checked"]:
        assert yt["sha1_10hex_matches"] == 555

    md = MD_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in md
    for tok in ("43.200", "8.640", "[-4, 45]", "555", "Mộc Tam Cục (3)", "Mộc nhị cục", "0,00%", "chinh_tinh | phu_tinh"):
        assert tok in md, f"Missing token {tok!r} in report"
