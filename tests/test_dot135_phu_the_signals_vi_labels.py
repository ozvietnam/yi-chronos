"""Hồi quy Đợt 135: Việt hóa nhãn sao trong dao_hoa_field.mo_ta của phu_the_signals.py (1.882/1.882 -> 0 rò snake_case)."""

from __future__ import annotations

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.phu_the_signals import _DAO_HONG_PHU_VI, DAO_HONG_PHU, read_phu_the_signals

STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]


def test_dot135_phu_the_signals_vietnamese_labels_all_slugs() -> None:
    assert set(_DAO_HONG_PHU_VI) == DAO_HONG_PHU
    lsi = {
        "chinh_tinh_per_palace": {"phu_the": ["tham_lang"], "ngo": ["tham_lang"]},
        "phu_tinh_per_palace": {"ngo": sorted(DAO_HONG_PHU)},
        "vong_sao_per_palace": {"ngo": []},
        "fn_to_chi": {"phu_the": "ngo", "menh": "dan", "thien_di": "than"},
        "tuan_chi": [],
        "triet_chi": [],
        "tu_hoa": [],
    }
    res = read_phu_the_signals(lsi)
    dh = res["dao_hoa_field"]
    assert dh is not None
    # Giữ nguyên mảng slug máy cho hợp đồng API
    assert set(dh["sao"]) == DAO_HONG_PHU
    for slug, vi in _DAO_HONG_PHU_VI.items():
        assert slug not in dh["mo_ta"]
        assert vi in dh["mo_ta"]


def test_dot135_zero_snake_case_leak_over_1440_live_charts() -> None:
    hits = 0
    for m in range(1, 13):
        for i in range(10):
            ys, yb = STEMS[i], BRANCHES[i % 12]
            for hb in BRANCHES:
                ls = cast_la_so(
                    lunar_month=m, lunar_day=15, hour_branch=hb,
                    year_stem=ys, year_branch=yb, gender="nam",
                )
                lsi = build_la_so_input(ls, "nam", birth_year=1984 + i, now_year=2026)
                dh = read_phu_the_signals(lsi)["dao_hoa_field"]
                if dh:
                    hits += 1
                    assert "_" not in dh["mo_ta"], f"Vẫn rò snake_case: {dh['mo_ta']!r}"
    assert hits > 0
