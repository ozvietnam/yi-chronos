"""Đợt 359 — Đồng bộ Giờ Mặt Trời thật & ADR-0040 cho POST /api/tu-vi/cap-truc."""
from __future__ import annotations

import math

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from api.main import app
from api.tu_vi_routes import _BirthGeoRequest


def test_cap_truc_matches_holistic_verify_on_phu_yen_solar_shift() -> None:
    client = TestClient(app)
    base = {"birth_datetime_local": "1990-08-14T10:50", "timezone": "Asia/Ho_Chi_Minh", "gender": "nam"}
    r_no_geo = client.post("/api/tu-vi/cap-truc", json=base)
    r_lon = client.post("/api/tu-vi/cap-truc", json={**base, "birth_longitude": 109.3})
    r_prov = client.post("/api/tu-vi/cap-truc", json={**base, "birth_province": "Tỉnh Phú Yên"})
    r_hv = client.post("/api/tu-vi/holistic-verify", json={**base, "birth_province": "Tỉnh Phú Yên"})
    assert r_no_geo.status_code == r_lon.status_code == r_prov.status_code == r_hv.status_code == 200
    assert r_lon.json() == r_prov.json()
    assert r_no_geo.json()["chan_dung_thong_nhat"] != r_lon.json()["chan_dung_thong_nhat"]
    assert r_hv.json()["gio_mat_troi_that"]["solar_hour_branch"] == "Ngọ"
    assert "Tham Lang và Vũ Khúc" in r_lon.json()["cap_truc"][0]["tang_2"]["vi_sao"]
    assert "Cự Môn và Thái Dương" in r_no_geo.json()["cap_truc"][0]["tang_2"]["vi_sao"]


def test_cap_truc_applies_adr0040_with_official_admin_province_name() -> None:
    client = TestClient(app)
    base = {"birth_datetime_local": "1970-06-15T07:30", "timezone": "Asia/Ho_Chi_Minh", "gender": "nam"}
    r_default = client.post("/api/tu-vi/cap-truc", json=base)
    r_tphcm = client.post("/api/tu-vi/cap-truc", json={**base, "birth_province": "TP. Hồ Chí Minh"})
    r_sg = client.post("/api/tu-vi/cap-truc", json={**base, "birth_province": "Sài Gòn"})
    r_hv = client.post("/api/tu-vi/holistic-verify", json={**base, "birth_province": "TP. Hồ Chí Minh"})
    assert r_default.status_code == r_tphcm.status_code == r_sg.status_code == r_hv.status_code == 200
    assert r_tphcm.json() == r_sg.json()
    assert r_tphcm.json()["chan_dung_thong_nhat"] != r_default.json()["chan_dung_thong_nhat"]
    assert r_hv.json()["gio_mat_troi_that"]["solar_hour_branch"] == "Mão"


@pytest.mark.parametrize(
    "extra",
    [
        {"birth_longitude": True},
        {"birth_longitude": False},
        {"birth_longitude": 181.0},
        {"birth_longitude": -181.0},
        {"birth_province": "x" * 65},
    ],
)
def test_cap_truc_rejects_invalid_geo_inputs_with_422(extra: dict[str, object]) -> None:
    client = TestClient(app)
    r = client.post(
        "/api/tu-vi/cap-truc",
        json={"birth_datetime_local": "1990-05-15T10:30", "gender": "nam", **extra},
    )
    assert r.status_code == 422


def test_cap_truc_schema_rejects_non_finite_longitude() -> None:
    for bad in (math.nan, math.inf, -math.inf):
        with pytest.raises(ValidationError):
            _BirthGeoRequest(birth_datetime_local="1990-05-15T10:30", gender="nam", birth_longitude=bad)
