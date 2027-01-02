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


def test_tet_que_dau_xuan_endpoint() -> None:
    r = _client.get(
        "/api/phong-thuy/tet-que-dau-xuan",
        params={"target_date": "2027-02-06", "hour_branch": "Thìn", "topic_vi": "Khai xuân"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["method"] == "mai_hoa_thoi_khoi"
    for key in ("chinh_quai", "ho_quai", "bien_quai", "moving_line", "the_dung_summary_vi", "note_vi"):
        assert body.get(key)
    assert "tiên tri chắc chắn" in body["note_vi"]
    assert body["the_dung_relation"] == "Nguồn hỗ trợ nuôi dưỡng thế hiện tại"
    assert body["bien_relation"] == "Nguồn hỗ trợ nuôi dưỡng thế hiện tại"

    for bad_params in (
        {"target_date": "2027-02-06", "hour_branch": "Sai"},
        {"target_date": "2027-02-30", "hour_branch": "Thìn"},
        {"target_date": "2027-02-06", "timezone": "Mars/Olympus"},
    ):
        assert _client.get("/api/phong-thuy/tet-que-dau-xuan", params=bad_params).status_code == 422


def test_tet_phuong_vi_2027_endpoint() -> None:
    r = _client.get(
        "/api/phong-thuy/tet-phuong-vi-2027",
        params={"birth_year": 1990, "gender": "nam", "survey_year": 2027, "solar_month_index": 1},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["survey_year"] == 2027
    assert body["tet_day_date"] == "2027-02-06"
    assert body["cung_phi"]["quai"]
    assert body["cat_directions"] and body["hung_directions"]
    for key in ("thai_tue_palace", "tue_pha_palace", "tam_sat_palace", "year_center_star"):
        assert body["phi_tinh"].get(key)

    for bad_params in (
        {"birth_year": 1899, "gender": "nam"},
        {"birth_year": 1990, "gender": "khac"},
        {"birth_year": 1990, "survey_year": 2027, "solar_month_index": 13},
        {"birth_year": 1990, "timezone": "Mars/Olympus"},
    ):
        assert _client.get("/api/phong-thuy/tet-phuong-vi-2027", params=bad_params).status_code == 422
