"""Khóa tái lập Đợt 79: 3 định lý đại số trên `518.400` lá (`Đẩu Quân`, `Hỏa/Linh` `3` lối, `Thiên Lương`)."""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi import an_sao as an
from engine.tu_vi.dau_quan import compute_dau_quan

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-79-dau-quan-hoa-linh-thien-luong-518k.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "41-BA-DINH-LY-DAI-SO-DAU-QUAN-HOA-LINH-VA-THIEN-LUONG-518K.md"


def test_dot79_json_invariants() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert d["total_charts"] == 518400

    dq = d["dau_quan"]
    assert dq["sum_dq_plus_menh_minus_ln_mod12"] == [2]
    assert len(dq["yang_year_palaces"]) == 6
    assert len(dq["yin_year_palaces"]) == 6
    assert not (set(dq["yang_year_palaces"]) & set(dq["yin_year_palaces"]))
    assert dq["tu_tuc_hits_in_ngo_year"] == 0

    hl = d["hoa_linh_3_schools"]
    assert hl["unique_combos"] == 1440
    assert hl["agreements"]["tc_tt_both"]["count"] == 43200
    assert hl["agreements"]["tc_vn_both"]["count"] == 86400
    assert hl["agreements"]["tc_vn_hoa"]["count"] == 302400
    assert hl["agreements"]["tc_vn_linh"]["count"] == 302400
    assert hl["tc_vn_both_hours"] == ["Ngọ", "Tý"]
    assert hl["collisions"]["Trung Châu"] == 0
    assert hl["collisions"]["Toàn Thư"] == 0
    assert hl["collisions"]["Phần lớn sách Việt"] == 43200

    tl = d["thien_luong"]
    assert tl["bac_tuoi_years_out_of_60"] == {"1": 12, "2": 12, "3": 12, "4": 12, "5": 12}
    assert tl["am_duong_thuan_ly_true"] == 259200
    assert tl["am_duong_thuan_ly_false"] == 259200
    assert tl["pair_vong_distinct"] == 8
    assert len(tl["impossible_pairs"]) == 8
    assert set(tl["pair_vong_counts"].values()) == {64800}
    assert tl["dong_luc_doi_nguoi_total"] == 129600
    assert tl["dong_luc_doi_nguoi_pct"] == 25.0


def test_dot79_live_dau_quan_ngo_and_md_tokens() -> None:
    branches = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
    # Verify Tử Tức (offset 3 from Mệnh) never gets Đẩu Quân in Ngọ year
    for m_num in range(1, 13):
        for hi, hb in enumerate(branches):
            dq_i = compute_dau_quan("Ngọ", m_num, hb)["dau_quan_branch_index"]
            menh_i = an.cung_menh_index(m_num, hi + 1)
            assert (menh_i - dq_i) % 12 != 3

    md = MD_PATH.read_text(encoding="utf-8")
    for tok in (
        "518.400", "1.728", "1.440", "43.200", "86.400", "302.400",
        "58,3333%", "16,6667%", "8,3333%", "103.680", "259.200",
        "64.800", "129.600", "25,0%", "8 / 16", "0 / 144", "Ngọ",
    ):
        assert tok in md, f"Missing token {tok!r}"
