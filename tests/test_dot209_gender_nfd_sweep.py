"""Kiểm thử Đợt 209: quét sạch lỗi Unicode NFD/'Tị' ở gender_lens, bat_tu.cast, lien_hoa.cast & ha_lac.nguyen_duong."""

from __future__ import annotations

import unicodedata

import pytest

from engine.bat_tu.cast import cast_bat_tu
from engine.ha_lac.nguyen_duong import _que_thuan, hour_branch_rank
from engine.lien_hoa.cast import cast_lien_hoa
from engine.tinh_duyen.gender_lens import norm_gender


def test_gender_lens_norm_gender_handles_nfd_ong() -> None:
    """Trước vá NFD('ông') bị lật thành 'nu'; sau vá khớp 'nam'."""
    assert norm_gender(unicodedata.normalize("NFD", "ông")) == "nam"
    assert norm_gender(f"  {unicodedata.normalize('NFD', 'ÔNG')}  ") == "nam"
    assert norm_gender(unicodedata.normalize("NFD", "nữ")) == "nu"
    assert norm_gender(None) == "nu"


def test_bat_tu_and_lien_hoa_cast_accept_nfd_female() -> None:
    nfd_nu = unicodedata.normalize("NFD", "nữ")
    bt_nfc = cast_bat_tu(birth_datetime_local="1990-08-15T09:00", gender="nữ")
    bt_nfd = cast_bat_tu(birth_datetime_local="1990-08-15T09:00", gender=f"  {nfd_nu.upper()}  ")
    assert bt_nfd == bt_nfc
    assert bt_nfd["gender"] == "nữ"

    lh_nfc = cast_lien_hoa(number_right_hand=3, number_left_hand=5, gender="nữ")
    lh_nfd = cast_lien_hoa(number_right_hand=3, number_left_hand=5, gender=f" {nfd_nu} ")
    assert lh_nfd == lh_nfc
    assert lh_nfd["gender"] == "nữ"

    with pytest.raises(ValueError):
        cast_bat_tu(birth_datetime_local="1990-08-15T09:00", gender="sai")
    with pytest.raises(ValueError):
        cast_lien_hoa(number_right_hand=3, number_left_hand=5, gender="")


def test_ha_lac_nguyen_duong_accepts_nfd_gender_and_ti() -> None:
    assert hour_branch_rank("Tị") == hour_branch_rank("Tỵ")
    assert hour_branch_rank(unicodedata.normalize("NFD", "tị")) == hour_branch_rank("Tỵ")
    assert hour_branch_rank(unicodedata.normalize("NFD", "mùi")) == hour_branch_rank("Mùi")

    nfd_nu = unicodedata.normalize("NFD", "nữ")
    assert _que_thuan(True, 1, True, f" {nfd_nu.upper()} ", True) == _que_thuan(True, 1, True, "nữ", True)
    with pytest.raises(ValueError):
        _que_thuan(True, 1, True, None, True)
    with pytest.raises(ValueError):
        hour_branch_rank("Không hợp lệ")
