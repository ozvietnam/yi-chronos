# -*- coding: utf-8 -*-
"""Hồi quy YICHRONOS-322 (P0/P1/P2):
1. Cụm family (`family-resonance`, `gps-day-with-family`, `van-trong-van-with-family`):
   không còn sập HTTP 500 hay trả HTTP 200 `{status: "error"}` khi thiếu/sai dữ liệu -> HTTP 422.
2. `POST /api/bat-tu/ai-chat`: bắt buộc đăng nhập (HTTP 401 TRƯỚC 422), lỗi ngày sinh trả HTTP 422.
3. `POST /api/bat-tu/compat-batch`: kiểm khóa `year_branch` + `nap_am_element` -> HTTP 422 khi sai.
4. `engine/dong_y/health_monthly_view.py`: bỏ tên tác giả sách hiện đại khỏi `sources`.
"""
from __future__ import annotations

from fastapi.testclient import TestClient


def test_family_endpoints_return_422_never_500_or_200_error() -> None:
    from api.main import app

    c = TestClient(app)
    bad_family_bodies = [
        {"members": []},
        {"members": [{"name": "A"}]},
        {"members": [{"role": "self", "birth_year": "bad"}]},
        {"members": [{"role": "self", "birth_year": 1988, "birth_datetime_local": "bad"}]},
        {"members": [{"role": "self", "birth_year": 1988}], "wedding_datetime_local": "bad"},
        {"members": [{"role": "self", "birth_year": 1988}], "wedding_timezone": "Bad/Zone"},
    ]
    for body in bad_family_bodies:
        r = c.post("/api/family-resonance", json=body)
        assert r.status_code == 422, (body, r.status_code, r.text)

    assert c.post("/api/gps-day-with-family", json={}).status_code == 422
    assert c.post("/api/van-trong-van-with-family", json={}).status_code == 422

    # Hợp lệ vẫn trả 200 ok
    r_ok = c.post("/api/family-resonance", json={"members": [{"role": "self", "name": "A", "birth_year": 1990}]})
    assert r_ok.status_code == 200 and r_ok.json()["status"] == "ok"


def test_bat_tu_ai_chat_requires_auth_before_422_and_validates_birth() -> None:
    from api.main import app, require_caller

    c = TestClient(app)
    # Ẩn danh: 401 trước cả 422 validation
    assert c.post("/api/bat-tu/ai-chat", json={}).status_code == 401
    assert c.post(
        "/api/bat-tu/ai-chat",
        json={"birth_datetime_local": "1988-06-05T23:30", "gender": "nam", "question": "test"},
    ).status_code == 401

    app.dependency_overrides[require_caller] = lambda: {"user_id": "u1", "role": "user"}
    try:
        r_bad = c.post(
            "/api/bat-tu/ai-chat",
            json={"birth_datetime_local": "bad", "gender": "nam", "question": "test"},
        )
        assert r_bad.status_code == 422, (r_bad.status_code, r_bad.text)
    finally:
        app.dependency_overrides.pop(require_caller, None)


def test_compat_batch_validates_compat_keys() -> None:
    from api.main import app
    from engine.bat_tu.gieo_duyen import compat_key

    c = TestClient(app)
    r_bad = c.post(
        "/api/bat-tu/compat-batch",
        json={"anchor": {"birth_year": 1988, "gender": "nam"}, "candidates": [{"birth_year": 1990, "gender": "nữ"}]},
    )
    assert r_bad.status_code == 422, (r_bad.status_code, r_bad.text)

    r_bad_group = c.post(
        "/api/bat-tu/compat-batch",
        json={
            "anchor": {**compat_key(1988), "menh_group": "invalid"},
            "candidates": [{"id": "c1", **compat_key(1990), "menh_group": "invalid"}],
        },
    )
    assert r_bad_group.status_code == 422, (r_bad_group.status_code, r_bad_group.text)

    r_ok = c.post(
        "/api/bat-tu/compat-batch",
        json={"anchor": compat_key(1988), "candidates": [{"id": "c1", **compat_key(1990)}]},
    )
    assert r_ok.status_code == 200 and r_ok.json()["count"] == 1


def test_dong_y_monthly_health_sources_clean() -> None:
    from pathlib import Path

    src = (Path(__file__).resolve().parents[1] / "engine/dong_y/health_monthly_view.py").read_text(encoding="utf-8")
    for bad in ("Thiệu Vĩ Hoa", "Trần Viên", "Lý Ngọc Sơn", "Lý Kiện Dân"):
        assert bad not in src, bad
