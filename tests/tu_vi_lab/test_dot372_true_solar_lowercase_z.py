"""Đợt 372 — Hỗ trợ hậu tố UTC chữ thường `'z'` trong `core/true_solar_time.py`."""
from __future__ import annotations

from core.true_solar_time import _std_meridian_for_gio, adjust_datetime, gio_mat_troi


def test_lowercase_z_matches_uppercase_z() -> None:
    assert _std_meridian_for_gio("1990-08-14T03:50:00z", "Asia/Ho_Chi_Minh") == 0.0
    assert adjust_datetime("1990-08-14T03:50:00z", 106.7, std_meridian=0.0) == adjust_datetime(
        "1990-08-14T03:50:00Z", 106.7, std_meridian=0.0
    )
    assert gio_mat_troi("1990-08-14T03:50z", "Asia/Ho_Chi_Minh", birth_longitude=106.7) == gio_mat_troi(
        "1990-08-14T03:50Z", "Asia/Ho_Chi_Minh", birth_longitude=106.7
    )
    assert gio_mat_troi("1990-08-14T02:50z", "Etc/GMT-8", birth_longitude=109.3) == "1990-08-14T10:03:00+00:00"
