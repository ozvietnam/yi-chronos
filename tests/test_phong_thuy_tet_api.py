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

    for bad_params in (
        {"target_date": "2027-02-06", "purpose": "invalid"},
        {"target_date": "2027-02-06", "timezone": "Mars/Olympus"},
        {"target_date": "2027-02-30", "purpose": "xuat_hanh"},
        {"target_date": "2027-02-06", "birth_year": 1899},
    ):
        assert _client.get("/api/phong-thuy/tet-xuat-hanh", params=bad_params).status_code == 422


def test_xong_dat_endpoint_and_dynamic_base_rate_3600() -> None:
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
    assert "15,22%" in body["disclaimer_vi"]

    # Dynamic disclaimer matches 2026 base rate (not hardcoded 2027's 15,22%)
    r_2026 = _client.get(
        "/api/phong-thuy/xong-dat",
        params={"host_year": 1984, "target_year": 2026, "top_k": 0, "include_base_rate": True},
    )
    assert r_2026.status_code == 200
    b26 = r_2026.json()
    assert b26["top_guests"] == []
    hi26 = f"{b26['base_rate_3600']['bands']['uu_tien_cao']['pct']:.2f}".replace(".", ",")
    assert f"{hi26}%" in b26["disclaimer_vi"]

    r_no_br = _client.get("/api/phong-thuy/xong-dat", params={"host_year": 1984, "include_base_rate": False})
    assert r_no_br.status_code == 200
    assert "base_rate_3600" not in r_no_br.json()

    for bad_params in (
        {"host_year": 1984, "min_guest_year": 2010, "max_guest_year": 1990},
        {"host_year": 1984, "top_k": 31},
    ):
        assert _client.get("/api/phong-thuy/xong-dat", params=bad_params).status_code == 422
