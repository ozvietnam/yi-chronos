"""Hồi quy 2 lỗi P1 hậu #591:
1. _validate_iso_datetime giới hạn năm 1850–2149 (chặn HTTP 500 trên 9999/0001).
2. POST /api/tu-vi/3-layer/from-birth trả HTTP 422 thay vì HTTP 500/KeyError cho đầu vào xấu/rỗng/ngoài biên.
"""

from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app


def test_3layer_from_birth_and_safety_check_bad_or_oob_dates_return_422() -> None:
    client = TestClient(app, raise_server_exceptions=False)
    for bad in (
        "",
        "   ",
        "bad",
        "9999-12-31T23:59:00+07:00",
        "9999-12-31T23:59:00-07:00",
        "0001-01-01T00:00:00",
        "0001-01-01T00:00:00+07:00",
        "1849-12-31T23:59:00",
        "2150-01-01T00:00:00",
    ):
        r3 = client.post(
            "/api/tu-vi/3-layer/from-birth",
            json={"birth_datetime_local": bad, "timezone": "Asia/Ho_Chi_Minh", "gender": "nam"},
        )
        assert r3.status_code == 422, (bad, r3.status_code, r3.text)

        rs = client.post(
            "/api/tu-vi/safety-check",
            json={"birth_datetime_local": bad, "timezone": "Asia/Ho_Chi_Minh", "gender": "nam"},
        )
        if bad.strip():
            assert rs.status_code == 422, (bad, rs.status_code, rs.text)
        else:
            assert rs.status_code in (400, 422), (bad, rs.status_code, rs.text)


def test_3layer_from_birth_bad_timezone_returns_422() -> None:
    client = TestClient(app, raise_server_exceptions=False)
    for bad_tz in ("", "Mars/Phobos", "   "):
        r = client.post(
            "/api/tu-vi/3-layer/from-birth",
            json={"birth_datetime_local": "1990-05-15T08:30:00", "timezone": bad_tz, "gender": "nam"},
        )
        assert r.status_code == 422, (bad_tz, r.status_code, r.text)


def test_3layer_from_birth_valid_date_still_200() -> None:
    from unittest.mock import patch

    client = TestClient(app, raise_server_exceptions=False)
    for dt_str, tz_str, exp_year in (
        ("1990-05-15T08:30:00", "Asia/Ho_Chi_Minh", 1990),
        (" 1945-06-15T00:30:00 ", "Asia/Ho_Chi_Minh", 1945),
        ("1966-01-20T23:30:00", " Etc/GMT-8 ", 1966),
        ("1850-01-01T00:00:00", "Asia/Ho_Chi_Minh", 1850),
        ("2149-12-31T23:59:00", "Asia/Ho_Chi_Minh", 2149),
    ):
        with patch("api.tu_vi_3layer.render_3_layer", return_value={"lop_1_chuyen_ve_anh": "ok"}) as m_render:
            r = client.post(
                "/api/tu-vi/3-layer/from-birth",
                json={"birth_datetime_local": dt_str, "timezone": tz_str, "gender": "nam"},
            )
        assert r.status_code == 200, (dt_str, tz_str, r.status_code, r.text)
        assert r.json()["lop_1_chuyen_ve_anh"] == "ok"
        assert m_render.call_args[0][0]["birth_year"] == exp_year


def test_3layer_from_birth_missing_la_so_returns_422() -> None:
    from unittest.mock import patch

    client = TestClient(app, raise_server_exceptions=False)
    with patch("api.tu_vi_routes.tu_vi_cast", return_value={"status": "error"}):
        r = client.post(
            "/api/tu-vi/3-layer/from-birth",
            json={"birth_datetime_local": "1990-05-15T08:30:00", "timezone": "Asia/Ho_Chi_Minh", "gender": "nam"},
        )
    assert r.status_code == 422, (r.status_code, r.text)
