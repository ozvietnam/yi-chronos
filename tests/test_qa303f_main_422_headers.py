"""Hồi quy QA Ca 303f:
1. POST /api/calendar-convert (solar) năm ngoài biên 1850–2149 trả 422 thay vì 500.
2. POST /api/ha-lac/luan-giai-sau với timezone không hợp lệ trả 422 thay vì 500.
3. Header bảo mật cơ bản (X-Content-Type-Options, X-Frame-Options, Referrer-Policy, HSTS qua HTTPS).
"""

from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app


def test_calendar_convert_solar_oob_returns_422_and_valid_200() -> None:
    client = TestClient(app, raise_server_exceptions=False)
    for bad in ("1700-06-05T23:30", "1849-12-31T23:30", "2150-01-01T00:00"):
        r = client.post("/api/calendar-convert", json={"datetime_local": bad, "source_calendar": "solar"})
        assert r.status_code == 422, (bad, r.status_code, r.text)
    ok = client.post("/api/calendar-convert", json={"datetime_local": "1990-05-15T23:30", "source_calendar": "solar"})
    assert ok.status_code == 200, (ok.status_code, ok.text)
    assert ok.json().get("early_zi_lunar_date")


def test_ha_lac_luan_giai_sau_invalid_tz_returns_422() -> None:
    client = TestClient(app, raise_server_exceptions=False)
    for bad_tz in ("Invalid/Zone", "Mars/Phobos"):
        r = client.post(
            "/api/ha-lac/luan-giai-sau",
            json={"birth_datetime_local": "1988-06-05T23:30", "gender": "nam", "timezone": bad_tz},
        )
        assert r.status_code == 422, (bad_tz, r.status_code, r.text)
    r_empty = client.post(
        "/api/ha-lac/luan-giai-sau",
        json={"birth_datetime_local": "1988-06-05T23:30", "gender": "nam", "timezone": ""},
    )
    assert r_empty.status_code == 200, (r_empty.status_code, r_empty.text)


def test_security_headers_present_and_hsts_on_https() -> None:
    client = TestClient(app, raise_server_exceptions=False)
    r = client.get("/api/health")
    assert r.headers.get("x-content-type-options") == "nosniff"
    assert r.headers.get("x-frame-options") == "SAMEORIGIN"
    assert r.headers.get("referrer-policy") == "strict-origin-when-cross-origin"
    r_https = client.get("/api/health", headers={"x-forwarded-proto": "https"})
    assert "max-age=31536000" in (r_https.headers.get("strict-transport-security") or "")
