"""Đợt 370 — `holistic_verifier.align_solar_clock_for_birth` tái dùng `normalize_aware_birth_local`:
1. Không nhảy +1h khi `Asia/Ho_Chi_Minh` 1970 mang offset `+07:00` / `Z` / `z`.
2. Không lùi đúp -2h ở biên `Etc/GMT-8` `1975-06-13T00:30+08:00`.
3. Xử lý đồng nhất `timezone="   "` với `""` và `None`.
4. Hỗ trợ hậu tố UTC chữ thường `'z'`.
"""
from __future__ import annotations

from engine.tu_vi.holistic_verifier import (
    _is_vn_default_tz,
    align_solar_clock_for_birth,
    verify_holistic_tu_vi_from_birth,
)


def test_hcm_1970_plus07_and_utc_do_not_jump_one_hour() -> None:
    dt_iso, clock, std, eff = align_solar_clock_for_birth("1970-06-15T07:30+07:00", "Asia/Ho_Chi_Minh")
    assert dt_iso == "1970-06-15T07:30:00+07:00"
    assert clock == "1970-06-15T07:30:00+07:00"
    assert std == 105.0 and eff == "Etc/GMT-7"

    dt_z, clock_z, _, _ = align_solar_clock_for_birth("1970-06-15T00:30z", "Asia/Ho_Chi_Minh")
    assert dt_z == "1970-06-15T07:30:00+07:00"
    assert clock_z == "1970-06-15T07:30:00+07:00"

    hv = verify_holistic_tu_vi_from_birth(
        birth_datetime_local="1970-06-15T07:30+07:00",
        gender="nam",
        timezone="Asia/Ho_Chi_Minh",
    )
    hv_bkk = verify_holistic_tu_vi_from_birth(
        birth_datetime_local="1970-06-15T07:30+07:00",
        gender="nam",
        timezone="Asia/Bangkok",
    )
    assert hv["gio_mat_troi_that"]["clock_datetime"] == "1970-06-15T07:30"
    assert hv["gio_mat_troi_that"]["clock_datetime"] == hv_bkk["gio_mat_troi_that"]["clock_datetime"]


def test_etc_gmt8_1975_boundary_does_not_double_shift() -> None:
    dt_iso, clock, std, eff = align_solar_clock_for_birth("1975-06-13T00:30+08:00", "Etc/GMT-8")
    assert dt_iso == "1975-06-12T23:30:00+07:00"
    assert clock == "1975-06-12T23:30:00+07:00"
    assert std == 105.0 and eff == "Etc/GMT-7"


def test_whitespace_tz_matches_empty_and_none() -> None:
    assert _is_vn_default_tz("   ") is True
    assert _is_vn_default_tz("") is True
    assert _is_vn_default_tz(None) is True  # type: ignore[arg-type]

    hv_ws = verify_holistic_tu_vi_from_birth(
        birth_datetime_local="1990-08-14T10:50",
        gender="nam",
        timezone="   ",
    )["gio_mat_troi_that"]
    assert hv_ws["std_meridian_deg"] == 105.0
    assert hv_ws["lon_deg"] == 105.85
    assert hv_ws["longitude_offset_min"] == 3.4
