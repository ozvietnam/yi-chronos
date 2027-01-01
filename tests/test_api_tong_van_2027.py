# -*- coding: utf-8 -*-
"""Kiểm thử API POST /api/cross-paradigm/tong-van-2027 (0-LLM, Zero-PII, ADR-0040)."""

from __future__ import annotations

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
    summary = d1["synthesis"]["plain_summary_vi"]
    assert "1990" not in summary and "05-17" not in summary and "08:30" not in summary
    assert isinstance(d1["latency_ms"], float)

    r2 = _client.post("/api/cross-paradigm/tong-van-2027", json={**payload, "gender": "nữ"})
    assert r2.status_code == 200
    assert r2.json()["status"] == "ok"

    # Bảo toàn múi giờ lịch sử Etc/GMT-8 (ADR-0040)
    r3 = _client.post(
        "/api/cross-paradigm/tong-van-2027",
        json={"birth_datetime_local": "1970-06-15T07:00:00", "gender": "nam", "timezone": "Etc/GMT-8"},
    )
    assert r3.status_code == 200
    assert r3.json()["timezone"] == "Asia/Ho_Chi_Minh"


def test_tong_van_2027_endpoint_rejects_bad_inputs() -> None:
    bad_tz = _client.post(
        "/api/cross-paradigm/tong-van-2027",
        json={"birth_datetime_local": "1990-05-17T08:30:00", "gender": "nam", "timezone": "Mars/Phobos"},
    )
    assert bad_tz.status_code == 422

    bad_gender = _client.post(
        "/api/cross-paradigm/tong-van-2027",
        json={"birth_datetime_local": "1990-05-17T08:30:00", "gender": "unknown"},
    )
    assert bad_gender.status_code == 422

    bad_birth = _client.post(
        "/api/cross-paradigm/tong-van-2027",
        json={"birth_datetime_local": "not-a-date", "gender": "nam"},
    )
    assert bad_birth.status_code == 422
