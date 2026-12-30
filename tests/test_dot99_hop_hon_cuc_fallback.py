"""Hồi quy Đợt 99: _tu_vi_compat() hỗ trợ cả khóa 'cuc' lẫn 'cuc_name' từ build_la_so_input()."""

from __future__ import annotations

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.hop_hon import _tu_vi_compat
from engine.tu_vi.la_so_input_builder import CUC_NAME_TO_CANON, build_la_so_input


def test_tu_vi_compat_accepts_cuc_name_from_build_la_so_input() -> None:
    c1 = cast_la_so(lunar_month=5, lunar_day=15, hour_branch="Ngọ", year_stem="Canh", year_branch="Ngọ", gender="nam")
    c2 = cast_la_so(lunar_month=2, lunar_day=10, hour_branch="Mão", year_stem="Ất", year_branch="Sửu", gender="nữ")
    i1 = build_la_so_input(c1, "nam")
    i2 = build_la_so_input(c2, "nữ")
    assert "cuc" not in i1 and "cuc_name" in i1

    r_name = _tu_vi_compat(i1, i2)
    r_canon = _tu_vi_compat(
        {**i1, "cuc": CUC_NAME_TO_CANON[i1["cuc_name"]]},
        {**i2, "cuc": CUC_NAME_TO_CANON[i2["cuc_name"]]},
    )
    assert r_name == r_canon
    assert r_name["diem"] == 60
    assert any("Cùng Cục Hỏa" in msg for _, msg in r_name["nhan_xet"])

    # Trường hợp sinh khắc giữa 2 Cục khác nhau (Mộc Tam Cục sinh Hỏa Lục Cục)
    c3 = cast_la_so(lunar_month=6, lunar_day=1, hour_branch="Mão", year_stem="Giáp", year_branch="Tý", gender="nữ")
    i3 = build_la_so_input(c3, "nữ")
    assert i1["cuc_name"] == "Hỏa Lục Cục" and i3["cuc_name"] == "Mộc Tam Cục"
    r_sinh = _tu_vi_compat(i1, i3)
    assert r_sinh["diem"] == 82
    assert any("Cục Mộc (người 2) sinh Cục Hỏa (người 1)" in msg for _, msg in r_sinh["nhan_xet"])

    # Khóa 'cuc' (nếu có và hợp lệ) vẫn được ưu tiên hơn 'cuc_name'
    r_pref = _tu_vi_compat({**i1, "cuc": "thuy_nhi_cuc"}, i3)
    assert any("Cục Thủy (người 1) sinh Cục Mộc (người 2)" in msg for _, msg in r_pref["nhan_xet"])
