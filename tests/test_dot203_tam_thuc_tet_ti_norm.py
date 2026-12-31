"""Kiểm thử Đợt 203: chuẩn hóa NFD, chữ thường, khoảng trắng và 'Tị' -> 'Tỵ' ở Trạch Nhật Tết & Đại Lục Nhâm."""

from __future__ import annotations

import unicodedata

import pytest

from engine.phong_thuy.tet_xuat_hanh import get_auspicious_hours_for_day
from engine.tam_thuc.dai_luc_nham import BRANCHES, STEMS, cast_dai_luc_nham


def test_tet_auspicious_hours_normalizes_nfd_case_and_ti() -> None:
    """get_auspicious_hours_for_day chấp nhận đủ 12 chi, NFD, chữ thường, khoảng trắng và 'Tị'."""
    for br in BRANCHES:
        base = get_auspicious_hours_for_day(br)
        assert len(base) == 12
        assert sum(1 for h in base if h["is_hoang_dao"]) == 6
        assert get_auspicious_hours_for_day(unicodedata.normalize("NFD", br)) == base
        assert get_auspicious_hours_for_day(f"  {br.lower()}  ") == base

    assert get_auspicious_hours_for_day("Tị") == get_auspicious_hours_for_day("Tỵ")
    assert get_auspicious_hours_for_day(unicodedata.normalize("NFD", "Tị")) == get_auspicious_hours_for_day("Tỵ")

    with pytest.raises(ValueError):
        get_auspicious_hours_for_day("")
    with pytest.raises(ValueError):
        get_auspicious_hours_for_day("Không Hợp Lệ")


def test_dai_luc_nham_normalizes_nfd_case_and_ti() -> None:
    """cast_dai_luc_nham chấp nhận NFD, chữ thường, khoảng trắng và 'Tị' ở cả chi ngày, giờ, Nguyệt Tướng."""
    base = cast_dai_luc_nham("Ất", "Tỵ", "Tỵ", "Tỵ")
    assert cast_dai_luc_nham("ất", "Tị", " tị ", unicodedata.normalize("NFD", "Tị")) == base

    base_mui = cast_dai_luc_nham("Đinh", "Mùi", "Ngọ", "Hợi")
    assert cast_dai_luc_nham(
        unicodedata.normalize("NFD", "Đinh"),
        f"  {unicodedata.normalize('NFD', 'mùi')} ",
        "ngọ",
        "hợi",
    ) == base_mui

    # Vẫn từ chối lệch âm dương (Giáp Tị -> Giáp Tỵ là không hợp lệ) và chuỗi rỗng
    with pytest.raises(ValueError):
        cast_dai_luc_nham("Giáp", "Tị", "Tý", "Hợi")
    with pytest.raises(ValueError):
        cast_dai_luc_nham("", "Tý", "Tý", "Hợi")
    assert len(STEMS) == 10 and len(BRANCHES) == 12
