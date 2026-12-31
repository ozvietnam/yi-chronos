"""Kiểm thử vệ sinh & siết biên (bổ sung sau Ca 334):
1. Toàn bộ 6 tuyến thiên văn còn lại chặn tọa độ ngoài biên lat ∈ [-90, 90], lon ∈ [-180, 180] bằng HTTP 422.
2. `LifeOverviewRequest` từ chối `gender='khac'` bằng HTTP 422 (không âm thầm đổi thành `'nam'`).
3. `POST /api/wiki-12-tang/simulate-route` gắn `Vary` và `Cache-Control: private, no-store`.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize(
    ("url", "params"),
    [
        ("/api/universe-now", {"lat": 999, "lon": 0}),
        ("/api/transit-hits", {"birth_at": "1990-05-15T10:30:00Z", "lat": -91, "lon": 0}),
        ("/api/progressed-chart", {"birth_at": "1990-05-15T10:30:00Z", "at_age": 30, "lat": 0, "lon": 181}),
        ("/api/lunar-returns", {"birth_at": "1990-05-15T10:30:00Z", "lat": 0, "lon": -181}),
        ("/api/solar-arc-hits", {"birth_at": "1990-05-15T10:30:00Z", "lat": 95, "lon": 0}),
        ("/api/solar-returns", {"birth_at": "1990-05-15T10:30:00Z", "lat": 0, "lon": 200}),
        ("/api/natal-universe", {"at": "1990-05-15T10:30:00", "lat": 999, "lon": 105.85}),
    ],
)
def test_all_remaining_astro_routes_reject_bad_coords(url: str, params: dict) -> None:
    r = client.get(url, params=params)
    assert r.status_code == 422, f"{url} {params} -> {r.status_code}: {r.text}"


def test_life_overview_rejects_invalid_gender() -> None:
    r = client.post(
        "/api/yi-wiki/life-overview",
        json={"birth_iso": "1990-05-15T10:30:00", "gender": "khac"},
    )
    assert r.status_code == 422, r.text
    assert "Giới tính" in r.text


def test_simulate_route_sets_private_cache_headers() -> None:
    r = client.post("/api/wiki-12-tang/simulate-route", json={"school": "bat_tu", "facts": {}})
    assert r.status_code == 200
    assert "private" in r.headers.get("cache-control", "").lower()
    assert "no-store" in r.headers.get("cache-control", "").lower()
    assert "cookie" in r.headers.get("vary", "").lower()
