"""Hồi quy QA Ca 303f:
1. POST /api/calendar-convert (solar) đủ 1850–2149 (gồm 29/02, 30/02 âm & ngày biên 2054-05-07 / 2062-04-09) và trả 422 ngoài biên.
2. POST /api/ha-lac/luan-giai-sau với timezone không hợp lệ trả 422 tiếng Việt sạch ("" chuẩn hoá về Asia/Ho_Chi_Minh).
3. Header bảo mật cơ bản & HSTS (chỉ khi HTTPS / x-forwarded-proto đầu tiên = https, chuẩn hoá chữ hoa/thường & khoảng trắng).
"""

from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app


def test_calendar_convert_solar_bounds_and_lunar_feb29_30() -> None:
    client = TestClient(app, raise_server_exceptions=False)
    for bad in ("1700-06-05T23:30", "1849-12-31T23:30", "2150-01-01T00:00"):
        r = client.post("/api/calendar-convert", json={"datetime_local": bad, "source_calendar": "solar"})
        assert r.status_code == 422, (bad, r.status_code, r.text)
    for ok_dt, exp_prefix in (
        ("1850-01-01T00:00", "1849-11-19T00:00:00"),
        ("1851-08-27T10:00", "1851-08-01T10:00:00"),
        ("2025-03-28T10:00", "2025-02-29T10:00:00"),
        ("2026-04-16T10:00", "2026-02-29T10:00:00"),
        ("2054-05-07T10:00", "2054-03-30T10:00:00"),
        ("2062-04-09T10:00", "2062-02-30T10:00:00"),
        ("2149-12-31T23:30", "2149-12-02T23:30:00"),
    ):
        ok = client.post("/api/calendar-convert", json={"datetime_local": ok_dt, "source_calendar": "solar"})
        assert ok.status_code == 200, (ok_dt, ok.status_code, ok.text)
        assert ok.json()["converted_datetime_local"].startswith(exp_prefix), (ok_dt, ok.json())
        if ok_dt.startswith("1851-08-27"):
            assert ok.json()["is_leap_month"] is False
    # Round-trip solar -> lunar -> solar trên biên 1850..2149
    from core.lunar_calendar import lunar_to_solar, solar_to_lunar
    for y, m, d in ((1850, 1, 1), (1851, 8, 27), (1900, 1, 1), (2025, 3, 28), (2054, 5, 7), (2062, 4, 9), (2149, 12, 31)):
        lu = solar_to_lunar(d, m, y, 7.0)
        assert lunar_to_solar(lu.day, lu.month, lu.year, lu.is_leap, 7.0) == (d, m, y)
    zi = client.post("/api/calendar-convert", json={"datetime_local": "1990-05-15T23:30", "source_calendar": "solar"})
    assert zi.status_code == 200 and zi.json().get("early_zi_lunar_date")


def test_ha_lac_luan_giai_sau_invalid_tz_returns_422_vietnamese() -> None:
    client = TestClient(app, raise_server_exceptions=False)
    for bad_tz in ("Invalid/Zone", "Mars/Phobos"):
        r = client.post(
            "/api/ha-lac/luan-giai-sau",
            json={"birth_datetime_local": "1988-06-05T23:30", "gender": "nam", "timezone": bad_tz},
        )
        assert r.status_code == 422, (bad_tz, r.status_code, r.text)
        assert r.json().get("detail") == "Ngày giờ sinh hoặc múi giờ không hợp lệ."
    r_empty = client.post(
        "/api/ha-lac/luan-giai-sau",
        json={"birth_datetime_local": "1988-06-05T23:30", "gender": "nam", "timezone": ""},
    )
    assert r_empty.status_code == 200, (r_empty.status_code, r_empty.text)


def test_security_headers_present_and_hsts_rules() -> None:
    client = TestClient(app, raise_server_exceptions=False)
    r = client.get("/api/health")
    assert r.headers.get("x-content-type-options") == "nosniff"
    assert r.headers.get("x-frame-options") == "SAMEORIGIN"
    assert r.headers.get("referrer-policy") == "strict-origin-when-cross-origin"
    assert "strict-transport-security" not in r.headers
    for hdrs in (
        {"x-forwarded-proto": "https"},
        {"X-Forwarded-Proto": " https , http "},
    ):
        rh = client.get("/api/health", headers=hdrs)
        assert "max-age=31536000" in (rh.headers.get("strict-transport-security") or ""), hdrs
    r_http = client.get("/api/health", headers={"x-forwarded-proto": "http, https"})
    assert "strict-transport-security" not in r_http.headers
