"""Hồi quy Đợt 170:
1. `loi_han.cho_khoi()` xử lý sạch năm sinh 4 chữ số (vd. `'1990'`) bằng `nam_am_lich_hien_tai() - _by + 1`,
   không còn văng `ValueError: Invalid isoformat string: '1990'`.
2. `chu_de.py` duyệt `sorted(TRU_CHINH)` và `sorted(GIA_VI)` để thứ tự trích dẫn cố định giữa các lần chạy.
"""
from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from engine.tu_vi import chu_de, from_birth, loi_han


def test_loi_han_cho_khoi_accepts_four_digit_year() -> None:
    chart = {"palaces": [], "chinh_tinh": {}, "phu_tinh": {}, "year_stem": "Giáp", "year_branch": "Tý"}
    captured: dict = {}

    def _spy(la_so, gender, *, birth_year=None, age_mu=None, **_kw):
        captured["birth_year"] = birth_year
        captured["age_mu"] = age_mu
        return {"chinh_tinh_per_palace": {}, "phu_tinh_per_palace": {}, "vong_sao_per_palace": {}, "fn_to_chi": {}, "tuan_chi": [], "triet_chi": [], "tu_hoa": []}

    with (
        patch.object(from_birth, "nam_am_lich_hien_tai", return_value=2026),
        patch("engine.tu_vi.la_so_input_builder.build_la_so_input", side_effect=_spy),
    ):
        res = loi_han.cho_khoi(chart, "nam", "1990", 0, "luu_nien")

    assert captured == {"birth_year": 1990, "age_mu": 37}
    assert set(res) == {"loi_sach", "loi_sach_nang"}


def test_chu_de_iterates_sorted_tru_chinh_and_gia_vi() -> None:
    src = Path(chu_de.__file__).read_text(encoding="utf-8")
    assert "for code in sorted(TRU_CHINH):" in src
    assert "for code in sorted(GIA_VI):" in src
    assert "for code in TRU_CHINH:" not in src
    assert "for code in GIA_VI:" not in src
