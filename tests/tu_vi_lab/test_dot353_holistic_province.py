"""Hồi quy Đợt 353: truyền `birth_province` qua `POST /api/tu-vi/holistic-verify` đồng bộ lá số & Giờ Mặt Trời thật."""
from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app


def test_holistic_verify_birth_province_shifts_chart_and_bounds() -> None:
    client = TestClient(app)

    r_py = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1990-08-14T10:50", "gender": "nam", "birth_province": "Phú Yên"},
    )
    assert r_py.status_code == 200
    d_py = r_py.json()
    assert d_py["gio_mat_troi_that"]["lon_deg"] == 109.3
    assert d_py["gio_mat_troi_that"]["solar_hour_branch"] == "Ngọ"
    assert d_py["tam_phuong_tu_chinh"]["menh"] == "Sửu"

    r_dn = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1990-08-14T10:30", "gender": "nam", "birth_province": "Đà Nẵng"},
    )
    assert r_dn.status_code == 200
    assert abs(r_dn.json()["gio_mat_troi_that"]["lon_deg"] - 108.22) < 0.05

    r_unknown = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1990-08-14T10:30", "gender": "nam", "birth_province": "Tinh Khong Ton Tai"},
    )
    assert r_unknown.status_code == 200
    assert r_unknown.json()["gio_mat_troi_that"]["lon_deg"] == 105.85

    r_long = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1990-08-14T10:30", "gender": "nam", "birth_province": "x" * 100},
    )
    assert r_long.status_code == 422
