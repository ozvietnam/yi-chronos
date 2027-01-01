"""Đợt 361 — Không neo nhầm kinh độ Hà Nội (105.85°E) khi múi giờ quốc tế không truyền địa lý."""
from __future__ import annotations

import pytest

from engine.tu_vi.holistic_verifier import verify_holistic_tu_vi_from_birth


@pytest.mark.parametrize(
    "tz,expected_std",
    [
        ("UTC", 0.0),
        ("Asia/Tokyo", 135.0),
        ("Etc/GMT-8", 120.0),
        ("America/New_York", -60.0),
    ],
)
def test_foreign_tz_without_geo_anchors_to_std_meridian(tz: str, expected_std: float) -> None:
    res = verify_holistic_tu_vi_from_birth(
        birth_datetime_local="1990-08-14T10:50",
        gender="nam",
        timezone=tz,
    )
    g = res["gio_mat_troi_that"]
    assert g["std_meridian_deg"] == expected_std
    assert g["lon_deg"] == expected_std
    assert g["longitude_offset_min"] == 0.0
    assert g["clock_hour_branch"] == "Tỵ"
    assert g["solar_hour_branch"] == "Tỵ"
    assert g["shifted_hour_branch"] is False


def test_vn_tz_keeps_hanoi_default_and_explicit_lon_still_overrides() -> None:
    vn = verify_holistic_tu_vi_from_birth(
        birth_datetime_local="1990-08-14T10:50",
        gender="nam",
        timezone="Asia/Ho_Chi_Minh",
    )["gio_mat_troi_that"]
    assert vn["std_meridian_deg"] == 105.0
    assert vn["lon_deg"] == 105.85
    assert vn["longitude_offset_min"] == 3.4

    jp_override = verify_holistic_tu_vi_from_birth(
        birth_datetime_local="1990-08-14T10:50",
        gender="nam",
        timezone="Asia/Tokyo",
        birth_longitude=139.69,
    )["gio_mat_troi_that"]
    assert jp_override["std_meridian_deg"] == 135.0
    assert jp_override["lon_deg"] == 139.69
    assert jp_override["solar_hour_branch"] == "Ngọ"
