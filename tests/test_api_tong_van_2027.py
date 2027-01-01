# -*- coding: utf-8 -*-
"""Kiểm thử API POST /api/cross-paradigm/tong-van-2027 (0-LLM, Zero-PII, ADR-0040, biên 422)."""

from __future__ import annotations

import json

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.cross_paradigm import router

_app = FastAPI()
_app.include_router(router)
_client = TestClient(_app)


def test_tong_van_2027_endpoint_valid_and_zero_pii() -> None:
    payload = {
        "birth_datetime_local": "1990-05-17T08:30:00",
        "gender": "nam",
        "timezone": "Asia/Ho_Chi_Minh",
    }
    r1 = _client.post("/api/cross-paradigm/tong-van-2027", json=payload)
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["status"] == "ok"
    assert d1["target_year"] == 2027
    assert d1["synthesis"]["schools_linked"] == ["bat_tu", "ha_lac", "mai_hoa"]
    dump = json.dumps(d1, ensure_ascii=False)
    assert "1990" not in dump and "05-17" not in dump and "08:30" not in dump
    assert isinstance(d1["latency_ms"], float)

    r2 = _client.post("/api/cross-paradigm/tong-van-2027", json={**payload, "gender": "nữ"})
    assert r2.status_code == 200
    assert r2.json()["status"] == "ok"

    # Bảo toàn múi giờ lịch sử Etc/GMT-8 (ADR-0040, khớp hợp đồng test_lui_gio_moi_cong)
    r3 = _client.post(
        "/api/cross-paradigm/tong-van-2027",
        json={"birth_datetime_local": "1970-06-15T07:00:00", "gender": "nam", "timezone": "Etc/GMT-8"},
    )
    assert r3.status_code == 200
    assert r3.json()["timezone"] == "Etc/GMT-8"

    # Hỗ trợ hậu tố chữ thường z qua doi_gio.norm_iso_z
    rz = _client.post(
        "/api/cross-paradigm/tong-van-2027",
        json={"birth_datetime_local": "1990-05-17T01:30:00z", "gender": "nam", "timezone": "Asia/Ho_Chi_Minh"},
    )
    assert rz.status_code == 200


def test_tong_van_2027_endpoint_rejects_bad_inputs() -> None:
    for bad in (
        {"birth_datetime_local": "1990-05-17T08:30:00", "gender": "nam", "timezone": "Mars/Phobos"},
        {"birth_datetime_local": "1990-05-17T08:30:00", "gender": "unknown"},
        {"birth_datetime_local": "not-a-date", "gender": "nam"},
        {"birth_datetime_local": "0001-01-01T00:00:00", "gender": "nam"},
        {"birth_datetime_local": "9999-12-31T23:59:59", "gender": "nam"},
        {"birth_datetime_local": "1990-05-17T08:30:00", "gender": "nam", "birth_mien": "trung"},
        {"birth_datetime_local": "1990-05-17T08:30:00", "gender": "nam", "birth_longitude": 181.0},
        {"birth_datetime_local": "1990-05-17T08:30:00", "gender": "nam", "birth_longitude": True},
    ):
        res = _client.post("/api/cross-paradigm/tong-van-2027", json=bad)
        assert res.status_code == 422, f"Mong 422 cho {bad}, nhận {res.status_code}"

    for raw_lon in ("NaN", "Infinity", "-Infinity"):
        res = _client.post(
            "/api/cross-paradigm/tong-van-2027",
            content=f'{{"birth_datetime_local":"1990-05-17T08:30:00","gender":"nam","birth_longitude":{raw_lon}}}',
            headers={"Content-Type": "application/json"},
        )
        assert res.status_code == 422, f"Mong 422 cho birth_longitude={raw_lon}, nhận {res.status_code}"
