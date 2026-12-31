# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Ca 304 (P1) — 11 tuyến Bát Tự & Đông Y trả HTTP 422 thay vì 500 khi đầu vào sai."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import app

_CA304_ROUTES = [
    "/api/bat-tu/hon-nhan",
    "/api/bat-tu/luan-giai",
    "/api/bat-tu/luc-than",
    "/api/bat-tu/luu-nien",
    "/api/bat-tu/marriage-years",
    "/api/bat-tu/su-nghiep",
    "/api/bat-tu/suc-khoe",
    "/api/bat-tu/tai-van",
    "/api/dong-y/synthesis",
    "/api/dong-y/today-brief",
    "/api/dong-y/weekly-plan",
]


@pytest.mark.parametrize("route", _CA304_ROUTES)
def test_ca304_invalid_birth_or_tz_returns_422_without_traceback(route: str) -> None:
    client = TestClient(app, raise_server_exceptions=False)
    for payload in (
        {"birth_datetime_local": "bad", "gender": "nam"},
        {"birth_datetime_local": "", "gender": "nam"},
        {"birth_datetime_local": "1990-05-15T08:30", "timezone": "Invalid/Zone", "gender": "nam"},
    ):
        resp = client.post(route, json=payload)
        assert resp.status_code == 422, (route, payload, resp.status_code, resp.text)
        body = resp.text.lower()
        assert "traceback" not in body, (route, resp.text)
        assert "/users/" not in body, (route, resp.text)
        assert resp.json().get("detail") == "Ngày giờ sinh hoặc múi giờ không hợp lệ."


def test_bat_tu_cast_requires_auth_401_and_returns_422_on_bad_input() -> None:
    client = TestClient(app, raise_server_exceptions=False)
    resp = client.post("/api/bat-tu/cast", json={"birth_datetime_local": "bad", "gender": "nam"})
    assert resp.status_code == 401, (resp.status_code, resp.text)

    from api.service_auth import require_caller

    app.dependency_overrides[require_caller] = lambda: {"caller": "test"}
    try:
        for payload in (
            {"birth_datetime_local": "bad", "gender": "nam"},
            {"birth_datetime_local": "1990-05-15T08:30", "timezone": "Invalid/Zone", "gender": "nam"},
        ):
            r422 = client.post("/api/bat-tu/cast", json=payload)
            assert r422.status_code == 422, (payload, r422.status_code, r422.text)
            assert r422.json().get("detail") == "Ngày giờ sinh hoặc múi giờ không hợp lệ."
    finally:
        app.dependency_overrides.pop(require_caller, None)
