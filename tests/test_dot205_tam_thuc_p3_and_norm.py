"""Kiểm thử Đợt 205: làm rõ tỷ lệ va chạm 194/720 & vá chuẩn hóa NFD/'Tị' ở Ngũ Vận Lục Khí và Bát Trạch."""

from __future__ import annotations

import unicodedata

import pytest

from engine.dong_y.ngu_van_luc_khi import phan_loai_van_khi_nam
from engine.phong_thuy.bat_trach import QUAI_BITS, du_nien_star


def test_phan_loai_van_khi_nam_normalizes_nfd_case_and_ti() -> None:
    """Chấm dứt lỗi trả chuỗi rỗng âm thầm khi nhận 'Tị', NFD hoặc chữ thường."""
    expected = phan_loai_van_khi_nam("Ất", "Tỵ")
    assert expected["tu_thien"] and expected["tai_tuyen"]
    assert phan_loai_van_khi_nam("Ất", "Tị") == expected
    assert phan_loai_van_khi_nam("  ất ", " tị ") == expected
    assert phan_loai_van_khi_nam(
        unicodedata.normalize("NFD", "Ất"),
        unicodedata.normalize("NFD", "Tị"),
    ) == expected

    exp_2027 = phan_loai_van_khi_nam("Đinh", "Mùi")
    assert phan_loai_van_khi_nam(
        unicodedata.normalize("NFD", "Đinh"),
        unicodedata.normalize("NFD", "mùi"),
    ) == exp_2027

    assert phan_loai_van_khi_nam("", "") == {"thai_qua_bat_cap": "", "tu_thien": "", "tai_tuyen": ""}


def test_du_nien_star_normalizes_nfd_and_case() -> None:
    """du_nien_star nhận đủ 8 quái với NFD, chữ thường, khoảng trắng và vẫn chặn tên sai."""
    for q1 in QUAI_BITS:
        for q2 in QUAI_BITS:
            base = du_nien_star(q1, q2)
            assert du_nien_star(unicodedata.normalize("NFD", q1), f"  {q2.lower()}  ") == base
    with pytest.raises(ValueError):
        du_nien_star("", "Khôn")
    with pytest.raises(ValueError):
        du_nien_star("Càn", "Sai")
