"""Khóa QA Ca 303 (Đợt 76): bỏ (Iron Rule #4/#6/#8) ở Hoàng Cực & chuẩn hóa gender='nu' ở Hà Lạc."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import app
from engine.ha_lac.cast import cast_ha_lac
from engine.hoang_cuc.cast import cast_hoang_cuc


def test_hoang_cuc_the_cuc_has_no_iron_rule_leak() -> None:
    res = cast_hoang_cuc(2026, with_atoms=False)
    assert "Iron Rule" not in res["paradigm_note"]
    assert "không phải lời đoán cát hung." in res["paradigm_note"]

    client = TestClient(app)
    r = client.get("/api/hoang-cuc/the-cuc", params={"year": 2026, "atoms": False})
    assert r.status_code == 200
    assert "Iron Rule" not in r.text


def test_ha_lac_gender_normalization_and_api_422() -> None:
    base = cast_ha_lac(birth_datetime_local="1995-08-15T14:00", timezone="Asia/Ho_Chi_Minh", gender="nữ")
    for alias in ("nu", "NU", " female ", "F"):
        alt = cast_ha_lac(birth_datetime_local="1995-08-15T14:00", timezone="Asia/Ho_Chi_Minh", gender=alias)
        assert alt["gender"] == "nữ"
        assert alt["tien_thien_quai"] == base["tien_thien_quai"]
        assert alt["hau_thien_quai"] == base["hau_thien_quai"]

    male_base = cast_ha_lac(birth_datetime_local="1995-08-15T14:00", timezone="Asia/Ho_Chi_Minh", gender="nam")
    assert cast_ha_lac(birth_datetime_local="1995-08-15T14:00", timezone="Asia/Ho_Chi_Minh", gender="male")["gender"] == male_base["gender"]

    with pytest.raises(ValueError, match="gender must be"):
        cast_ha_lac(birth_datetime_local="1995-08-15T14:00", timezone="Asia/Ho_Chi_Minh", gender="unknown")

    client = TestClient(app)
    payload_ok = {"birth_datetime_local": "1995-08-15T14:00", "timezone": "Asia/Ho_Chi_Minh", "gender": "nu"}
    payload_bad = {"birth_datetime_local": "1995-08-15T14:00", "timezone": "Asia/Ho_Chi_Minh", "gender": "invalid"}
    for path in ("/api/ha-lac/luan-giai", "/api/dong-y/ha-lac-tat-ach"):
        assert client.post(path, json=payload_ok).status_code == 200
        assert client.post(path, json=payload_bad).status_code == 422

    # HaLacCastRequest dùng Literal["nam", "nữ"] nên "nu" / "invalid" trả 422 sạch (không 500)
    payload_accent = {"birth_datetime_local": "1995-08-15T14:00", "timezone": "Asia/Ho_Chi_Minh", "gender": "nữ"}
    assert client.post("/api/ha-lac/luan-giai-sau", json=payload_accent).status_code == 200
    assert client.post("/api/ha-lac/luan-giai-sau", json=payload_ok).status_code == 422
    assert client.post("/api/ha-lac/luan-giai-sau", json=payload_bad).status_code == 422

    from fastapi import HTTPException
    from api.main import HaLacCastRequest, ha_lac_cast

    ok_cast = ha_lac_cast(HaLacCastRequest(**payload_accent), caller={"role": "guest"})
    assert ok_cast["ha_lac_state"]["gender"] == "nữ"
    bad_dt = {"birth_datetime_local": "not-a-date", "timezone": "Asia/Ho_Chi_Minh", "gender": "nữ"}
    with pytest.raises(HTTPException) as exc_info:
        ha_lac_cast(HaLacCastRequest(**bad_dt), caller={"role": "guest"})
    assert exc_info.value.status_code == 422
