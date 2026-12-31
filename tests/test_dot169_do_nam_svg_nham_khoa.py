"""Hồi quy Đợt 169: đồng bộ `do_nam_svg.TU_HOA` từ `an_sao.TU_HOA_TABLE`
để sửa lỗi rơi nhãn `▸ Khoa` và `Khoa Tả Phụ → ?` trên mọi năm Can Nhâm.
"""
from __future__ import annotations

from engine.tu_vi import an_sao, do_nam_svg


def test_tu_hoa_single_source_matches_an_sao() -> None:
    assert set(do_nam_svg.TU_HOA) == set(an_sao.TU_HOA_TABLE)
    for stem, row in an_sao.TU_HOA_TABLE.items():
        expected = tuple(row[lab] for lab in do_nam_svg.HOA_LABEL)
        assert do_nam_svg.TU_HOA[stem] == expected
    assert do_nam_svg.TU_HOA["Nhâm"][2] == "Tả Phù"
    assert "Iron Rule" not in (do_nam_svg.__doc__ or "")


def test_do_nam_svg_renders_all_four_badges_2020_2032() -> None:
    for year in range(2020, 2033):
        svg = do_nam_svg.do_nam_svg("1990-05-15 08:30", "nam", year)
        for lab in do_nam_svg.HOA_LABEL:
            assert f"▸ {lab} " in svg, f"Năm {year} thiếu nhãn {lab}"
        assert "→ ?" not in svg, f"Năm {year} bị rơi tọa độ cung ở ô tâm"
        if do_nam_svg.CAN[(year - 4) % 10] == "Nhâm":
            assert "▸ Khoa Tả Phù" in svg
