"""Đợt 366 — Không neo nhầm kinh độ Hà Nội (105.85°E) cho múi giờ UTC+7 ngoài Việt Nam."""
from __future__ import annotations

import pytest

from engine.tu_vi.holistic_verifier import verify_holistic_tu_vi_from_birth


@pytest.mark.parametrize(
    "tz",
    [
        "Asia/Bangkok",
        "Asia/Jakarta",
        "Asia/Phnom_Penh",
        "Asia/Vientiane",
    ],
)
def test_non_vn_utc7_without_geo_anchors_to_105_0(tz: str) -> None:
    res = verify_holistic_tu_vi_from_birth(
        birth_datetime_local="1990-08-14T10:50",
        gender="nam",
        timezone=tz,
    )
    g = res["gio_mat_troi_that"]
    assert g["std_meridian_deg"] == 105.0
    assert g["lon_deg"] == 105.0
    assert g["longitude_offset_min"] == 0.0
    assert g["clock_hour_branch"] == "Tỵ"
    assert g["solar_hour_branch"] == "Tỵ"


@pytest.mark.parametrize(
    "tz",
    [
        "Asia/Ho_Chi_Minh",
        "Asia/Saigon",
        "Etc/GMT-7",
        " asia/ho_chi_minh ",
    ],
)
def test_vn_tz_keeps_hanoi_105_85_default(tz: str) -> None:
    res = verify_holistic_tu_vi_from_birth(
        birth_datetime_local="1990-08-14T10:50",
        gender="nam",
        timezone=tz,
    )
    g = res["gio_mat_troi_that"]
    assert g["std_meridian_deg"] == 105.0
    assert g["lon_deg"] == 105.85
    assert g["longitude_offset_min"] == 3.4


def test_vn_historical_gmt8_anchors_to_105_0_and_explicit_lon_overrides() -> None:
    vn_hist = verify_holistic_tu_vi_from_birth(
        birth_datetime_local="1970-06-15T07:30",
        gender="nam",
        timezone="Etc/GMT-8",
    )["gio_mat_troi_that"]
    bkk_equiv = verify_holistic_tu_vi_from_birth(
        birth_datetime_local="1970-06-15T06:30",
        gender="nam",
        timezone="Asia/Bangkok",
    )["gio_mat_troi_that"]
    assert vn_hist["std_meridian_deg"] == 105.0
    assert vn_hist["lon_deg"] == 105.0
    assert vn_hist["longitude_offset_min"] == 0.0
    assert vn_hist["solar_datetime"] == bkk_equiv["solar_datetime"]

    bkk_explicit = verify_holistic_tu_vi_from_birth(
        birth_datetime_local="1990-08-14T10:50",
        gender="nam",
        timezone="Asia/Bangkok",
        birth_longitude=100.5,
    )["gio_mat_troi_that"]
    assert bkk_explicit["std_meridian_deg"] == 105.0
    assert bkk_explicit["lon_deg"] == 100.5
    assert bkk_explicit["longitude_offset_min"] == -18.0
