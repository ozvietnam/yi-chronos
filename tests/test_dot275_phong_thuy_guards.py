# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 275: chặn bool/NaN/Inf trên engine/phong_thuy."""
from __future__ import annotations

import pytest

from engine.phong_thuy import (
    analyze_building_physics,
    analyze_duong_trach,
    la_ban_lookup,
    nguyet_tinh_center,
    nien_tinh_center,
    phi_tinh_chart,
    solar_noon_altitude,
    van_of_year,
)


@pytest.mark.parametrize("bad_deg", [True, False, float("nan"), float("inf"), float("-inf")])
def test_la_ban_rejects_bool_and_non_finite(bad_deg: object) -> None:
    with pytest.raises(ValueError, match="số hữu hạn"):
        la_ban_lookup(bad_deg)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="số hữu hạn"):
        la_ban_lookup(180.0, magnetic_declination_deg=bad_deg)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad_int", [True, False, 2027.5, "2027"])
def test_phi_tinh_rejects_bool_and_non_int(bad_int: object) -> None:
    with pytest.raises(ValueError, match="số nguyên"):
        van_of_year(bad_int)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="số nguyên"):
        nien_tinh_center(bad_int)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="số nguyên"):
        nguyet_tinh_center(bad_int, 1)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="số nguyên"):
        nguyet_tinh_center(2027, bad_int)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="số nguyên"):
        phi_tinh_chart(bad_int, 1)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="số nguyên"):
        phi_tinh_chart(2027, bad_int)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad_val", [True, False, float("nan"), float("inf"), float("-inf")])
def test_building_physics_and_duong_trach_reject_bool_and_non_finite(bad_val: object) -> None:
    with pytest.raises(ValueError, match="số hữu hạn"):
        analyze_building_physics(bad_val)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="số hữu hạn"):
        analyze_building_physics(180.0, lat_deg=bad_val)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="số hữu hạn"):
        analyze_building_physics(180.0, lon_deg=bad_val)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="số hữu hạn"):
        analyze_building_physics(180.0, overhang_ratio=bad_val)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="số hữu hạn"):
        solar_noon_altitude(bad_val, 172)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="số hữu hạn"):
        analyze_duong_trach(180.0, year_or_birth=1990, lat_deg=bad_val)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="số nguyên"):
        solar_noon_altitude(21.03, True)  # type: ignore[arg-type]


def test_valid_phong_thuy_calls_unchanged() -> None:
    assert la_ban_lookup(180.0, magnetic_declination_deg=-0.5)["son"] == "Ngọ"
    assert phi_tinh_chart(2027, 1)["year_center_star"] == 9
    assert analyze_duong_trach(180.0, year_or_birth=1990, survey_year=2027)["phi_tinh"]["van"] == 9
