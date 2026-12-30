"""Regression tests for Đợt 25 Tử Vi bugfixes (`case_matcher.py`,
`case_studies.json`, `palace_weights.json`), backed by Đợt 23 audit proof.

Real before -> after (43.200 charts):
- `tu_phu_dan` (`Tả Phụ -> Tả Phù` + Tam Phương Tứ Chính): support_hit 360 (100%) -> 180 (50,0%)
- `khong_tu_thien_di` (Tam Phương Tứ Chính): support_hit 7.200 (100%) -> 5.400 (75,0%)
- `tu_lo_dung_manh` (`bac_si_belt` Tướng Quân): support_hit 0 (0,0%) -> 1.212 nam (33,7%) / 1.188 nữ (33,0%)
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.case_matcher import _load_cases, match_cases

ROOT = Path(__file__).resolve().parents[1]


def test_case_studies_data_fixes_and_clean_tone() -> None:
    raw = (ROOT / "data/tu_vi/case_studies.json").read_text(encoding="utf-8")
    assert "em từng nghi" not in raw
    assert "Em không claim" not in raw
    assert "Tả Phụ" not in raw
    assert "木二局" not in raw

    pats = {p["id"]: p for p in _load_cases()["patterns"]}
    assert "Tả Phù" in pats["tu_phu_dan"]["chart_pattern"]["supporting_stars_any"]
    assert pats["tu_pha_thin_tuat"]["chart_pattern"]["menh_branch_any"] == ["Sửu", "Mùi"]
    assert "Mộc tam cục" in pats["tu_lo_dung_manh"]["name_vi"]
    assert "Mộc nhị cục" not in pats["tu_lo_dung_manh"]["name_vi"]
    assert "Mộc tam cục (3)" in pats["tu_lo_dung_manh"]["historical_figures"][0]["lesson"]


def test_case_matcher_uses_bac_si_belt_and_tptc() -> None:
    # 1. Tử Lộ (Quý Sửu 9/09 Dần nam): Liêm Trinh & Tướng Quân đồng cung tại Thân -> +2
    tl_nam = cast_la_so(
        lunar_month=9, lunar_day=9, hour_branch="Dần",
        year_stem="Quý", year_branch="Sửu", gender="nam",
    )
    m_nam = {m["pattern_id"]: m for m in match_cases(tl_nam, top_n=10)["matches"]}
    assert "tu_lo_dung_manh" in m_nam
    assert any("Tướng Quân" in r for r in m_nam["tu_lo_dung_manh"]["reasons"])
    assert m_nam["tu_lo_dung_manh"]["score"] == 7  # 5 Liêm Trinh + 2 Tướng Quân

    # 2. Witness ngoài TPTC (Quý Sửu 1/20 Hợi nam): Mệnh Mão, Tướng Quân ở Thân -> KHÔNG cộng +2
    w_no_tq = cast_la_so(
        lunar_month=1, lunar_day=20, hour_branch="Hợi",
        year_stem="Quý", year_branch="Sửu", gender="nam",
    )
    m_no_tq = {m["pattern_id"]: m for m in match_cases(w_no_tq, top_n=10)["matches"]}
    assert m_no_tq["tu_lo_dung_manh"]["score"] == 5
    assert not any("Tướng Quân" in r for r in m_no_tq["tu_lo_dung_manh"]["reasons"])

    # 3. Khổng Tử (Canh Tuất 11/01 Tý nam): Thái Dương ở Thiên Di Ngọ (đối cung TPTC) vẫn hội chiếu
    kt = cast_la_so(
        lunar_month=11, lunar_day=1, hour_branch="Tý",
        year_stem="Canh", year_branch="Tuất", gender="nam",
    )
    m_kt = {m["pattern_id"]: m for m in match_cases(kt, top_n=10)["matches"]}
    assert "khong_tu_thien_di" in m_kt
    assert any("Thái Dương" in r for r in m_kt["khong_tu_thien_di"]["reasons"])

    # 4. Witness Tử Phủ Dần không có sao trợ trong TPTC (Giáp Tý 2/06 Sửu nam): score = 18 (không cộng khống)
    w_tp = cast_la_so(
        lunar_month=2, lunar_day=6, hour_branch="Sửu",
        year_stem="Giáp", year_branch="Tý", gender="nam",
    )
    m_tp = {m["pattern_id"]: m for m in match_cases(w_tp, top_n=10)["matches"]}
    assert m_tp["tu_phu_dan"]["score"] == 18
    assert not any("Có sao trợ" in r for r in m_tp["tu_phu_dan"]["reasons"])

    # 5. Witness Tử Phủ Dần có Tả Phù trong TPTC (m=11, d=6, giờ Tuất -> Tả Phù tại Dần = Mệnh!)
    w_ta_phu = cast_la_so(
        lunar_month=11, lunar_day=6, hour_branch="Tuất",
        year_stem="Giáp", year_branch="Tý", gender="nam",
    )
    assert w_ta_phu["menh_index"] == 2 and w_ta_phu["chinh_tinh"]["Tử Vi"] == 2
    assert w_ta_phu["phu_tinh"]["Tả Phù"] == 2
    m_tap = {m["pattern_id"]: m for m in match_cases(w_ta_phu, top_n=10)["matches"]}
    assert any("Tả Phù" in r for r in m_tap["tu_phu_dan"]["reasons"])


def test_palace_weights_metadata_matches_actual_6_tiers() -> None:
    pw = json.loads((ROOT / "data/tu_vi/palace_weights.json").read_text(encoding="utf-8"))
    assert "7 tiers" not in pw["paradigm_note"]
    assert "6 tầng" in pw["paradigm_note"]
    assert len(pw["tiers"]) == 6
    assert sum(len(v["palaces"]) for v in pw["tiers"].values()) == 12
    assert "0,91" in pw["engine_notes"]["special_rule"]
    assert "[-4, +45]" in pw["engine_notes"]["usage"]
