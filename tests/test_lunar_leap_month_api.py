"""Kiểm tra tra tháng nhuận và đổi ngày Âm → Dương (gồm chặn ngày 30 tháng thiếu)."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import app
from core.lunar_calendar import leap_month_of_year, lunar_to_solar, solar_to_lunar


def test_leap_month_of_year():
    # Trước 2000 (bắt lỗi cắt số âm `int(l / 2pi)` trong _sun_longitude).
    # Lưu ý lịch VN (UTC+7) khác lịch TQ (UTC+8): Đông Chí 1984 rơi vào 21/12 23:23 giờ HN
    # (22/12 00:23 giờ Bắc Kinh) nên VN không nhuận tháng 10/1984 mà nhuận tháng 2/1985 (nổi tiếng Tết Ất Sửu 1985 lệch 1 tháng).
    assert leap_month_of_year(1984) is None
    assert leap_month_of_year(1985) == 2
    assert leap_month_of_year(1987) == 7
    assert leap_month_of_year(1987, time_zone=8.0) == 6
    assert leap_month_of_year(1990) == 5
    assert leap_month_of_year(1993) == 3
    assert leap_month_of_year(1995) == 8
    assert leap_month_of_year(1998) == 5
    # Sau 2000 (bắt lỗi dịch dấu `c1 -= a + b` trong _new_moon)
    assert leap_month_of_year(2023) == 2
    assert leap_month_of_year(2025) == 6
    assert leap_month_of_year(2024) is None


def test_tet_va_ngay_truoc_2000():
    # Tết VN 1985 (21/01 — khác TQ 20/02) và 1998 (28/01).
    # Sóc tháng 8 nhuận 1995 là 24/09 23:54 giờ HN (25/09 00:54 giờ Bắc Kinh) → 15/8 nhuận VN = 08/10/1995.
    assert lunar_to_solar(1, 1, 1985, False, 7.0) == (21, 1, 1985)
    assert lunar_to_solar(1, 1, 1998, False, 7.0) == (28, 1, 1998)
    assert lunar_to_solar(15, 8, 1995, True, 7.0) == (8, 10, 1995)
    ld = solar_to_lunar(20, 6, 1990, 7.0)
    assert (ld.day, ld.month, ld.year, ld.is_leap) == (28, 5, 1990, False)


def test_calendar_leap_month_endpoint():
    c = TestClient(app)
    r2023 = c.get("/api/calendar-leap-month?year=2023")
    assert r2023.status_code == 200 and r2023.json() == {"year": 2023, "leap_month": 2}
    r2024 = c.get("/api/calendar-leap-month?year=2024")
    assert r2024.status_code == 200 and r2024.json() == {"year": 2024, "leap_month": None}
    assert c.get("/api/calendar-leap-month?year=1800").status_code == 422
    assert c.get("/api/calendar-leap-month?year=2200").status_code == 422


def test_lunar_to_solar_and_invalid_day_30():
    assert lunar_to_solar(15, 8, 1990, False, 7.0) == (3, 10, 1990)
    # Tìm 1 tháng âm thiếu trong năm 2024 (chỉ có 29 ngày)
    short_month = None
    for m in range(1, 13):
        try:
            lunar_to_solar(30, m, 2024, False, 7.0)
        except ValueError:
            short_month = m
            break
    assert short_month is not None, "Năm 2024 phải có ít nhất một tháng âm thiếu (29 ngày)"

    c = TestClient(app)
    ok = c.post("/api/calendar-convert", json={
        "datetime_local": "1990-08-15T08:00:00",
        "source_calendar": "lunar",
        "is_leap_month": False,
        "timezone": "Asia/Ho_Chi_Minh",
    })
    assert ok.status_code == 200
    assert ok.json()["converted_datetime_local"].startswith("1990-10-03T08:00:00")

    bad = c.post("/api/calendar-convert", json={
        "datetime_local": f"2024-{short_month:02d}-30T08:00:00",
        "source_calendar": "lunar",
        "is_leap_month": False,
        "timezone": "Asia/Ho_Chi_Minh",
    })
    assert bad.status_code == 400
    assert "không tồn tại" in bad.json()["detail"]

    bad_leap = c.post("/api/calendar-convert", json={
        "datetime_local": "2024-06-01T08:00:00",
        "source_calendar": "lunar",
        "is_leap_month": True,
        "timezone": "Asia/Ho_Chi_Minh",
    })
    assert bad_leap.status_code == 400


def test_leap_month_roundtrip():
    d, m, y = lunar_to_solar(15, 6, 2025, is_leap=True, time_zone=7.0)
    back = solar_to_lunar(d, m, y, time_zone=7.0)
    assert (back.day, back.month, back.year, back.is_leap) == (15, 6, 2025, True)
