# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 276: chặn OverflowError (int khổng lồ) và bool trên Bát Trạch, Xông Đất & Tết 2027."""
from __future__ import annotations

import pytest

from engine.phong_thuy.bat_trach import evaluate_bat_trach
from engine.phong_thuy.la_ban_24_son import la_ban_lookup
from engine.phong_thuy.tet_xuat_hanh import evaluate_tet_day
from engine.phong_thuy.vat_ly_kien_truc import analyze_building_physics
from engine.phong_thuy.xong_dat import evaluate_xong_dat_pair, jiazi_info, year_to_jiazi_index


def test_huge_int_raises_value_error_not_overflow() -> None:
    with pytest.raises(ValueError, match="số hữu hạn"):
        la_ban_lookup(10**400)
    with pytest.raises(ValueError, match="số hữu hạn"):
        analyze_building_physics(10**400)


@pytest.mark.parametrize("bad_bool", [True, False])
def test_bat_trach_xong_dat_tet_reject_bool(bad_bool: bool) -> None:
    with pytest.raises(ValueError, match="bool"):
        evaluate_bat_trach(bad_bool, "nam", 180.0)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="số nguyên"):
        year_to_jiazi_index(bad_bool)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="số nguyên"):
        jiazi_info(bad_bool)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="số nguyên"):
        evaluate_xong_dat_pair(bad_bool, 1990, 2027)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="số nguyên"):
        evaluate_tet_day("2027-02-06", birth_year=bad_bool)  # type: ignore[arg-type]


def test_valid_tet_xong_dat_bat_trach_unchanged() -> None:
    assert year_to_jiazi_index(2027) == 43
    assert evaluate_bat_trach(1990, "nam", 180.0)["facing_quai"] == "Ly"
    assert evaluate_tet_day("2027-02-06", birth_year=1990)["can_chi"]["year"] == "Đinh Mùi"
