# -*- coding: utf-8 -*-
"""API tests for Đợt 13: /api/phong-thuy/tet-xuat-hanh & /api/phong-thuy/xong-dat."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.phong_thuy_routes import router

_app = FastAPI()
_app.include_router(router)
_client = TestClient(_app)


def test_tet_xuat_hanh_endpoint_and_hac_than_overlap() -> None:
    r = _client.get("/api/phong-thuy/tet-xuat-hanh", params={"target_date": "2027-02-06", "purpose": "xuat_hanh"})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["directions"]["hac_than"]["in_heaven"] is False
    assert body["directions"]["hac_than_overlap_note_vi"] is not None

    r_sky = _client.get("/api/phong-thuy/tet-xuat-hanh", params={"target_date": "2027-03-15", "purpose": "khai_truong"})
    assert r_sky.status_code == 200
    assert r_sky.json()["directions"]["hac_than_overlap_note_vi"] is None

    r_bad_purpose = _client.get("/api/phong-thuy/tet-xuat-hanh", params={"target_date": "2027-02-06", "purpose": "invalid"})
    assert r_bad_purpose.status_code == 422

    r_bad_tz = _client.get("/api/phong-thuy/tet-xuat-hanh", params={"target_date": "2027-02-06", "timezone": "Mars/Olympus"})
    assert r_bad_tz.status_code == 422


def test_xong_dat_endpoint_and_base_rate_3600() -> None:
    r = _client.get(
        "/api/phong-thuy/xong-dat",
        params={"host_year": 1984, "target_year": 2027, "top_k": 5, "include_base_rate": True},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert len(body["top_guests"]) == 5
    assert all(not g["has_clash"] for g in body["top_guests"])
    br = body["base_rate_3600"]
    assert br["total_pairs"] == 3600
    assert br["no_clash"]["hit_count"] == 3025

    r_bad = _client.get(
        "/api/phong-thuy/xong-dat",
        params={"host_year": 1984, "min_guest_year": 2010, "max_guest_year": 1990},
    )
    assert r_bad.status_code == 422
