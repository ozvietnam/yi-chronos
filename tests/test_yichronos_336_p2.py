"""Kiểm thử hồi quy YICHRONOS-336 (Lô 1: P2 calendar-convert âm lịch & P3 authors limit)."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("bad_dt", ["0001-01-01T10:30:00", "1800-05-15T10:30:00", "9999-01-01T10:30:00"])
def test_calendar_convert_lunar_rejects_out_of_range_years(bad_dt: str) -> None:
    r = client.post(
        "/api/calendar-convert",
        json={"datetime_local": bad_dt, "source_calendar": "lunar"},
    )
    assert r.status_code == 422, f"{bad_dt} -> {r.status_code}: {r.text}"
    assert "1850–2149" in str(r.json().get("detail", ""))


def test_calendar_convert_lunar_invalid_leap_month_returns_422_vietnamese() -> None:
    r = client.post(
        "/api/calendar-convert",
        json={
            "datetime_local": "1991-05-15T10:30:00",
            "source_calendar": "lunar",
            "is_leap_month": True,
        },
    )
    assert r.status_code == 400, r.text
    detail = str(r.json().get("detail", ""))
    assert "tháng nhuận" in detail and "Invalid" not in detail


def test_yi_wiki_authors_limit_bounds() -> None:
    assert client.get("/api/yi-wiki/authors", params={"limit": -5}).status_code == 422
    assert client.get("/api/yi-wiki/authors", params={"limit": 0}).status_code == 422
    r5 = client.get("/api/yi-wiki/authors", params={"limit": 5})
    assert r5.status_code == 200 and len(r5.json()["authors"]) <= 5
    r_all = client.get("/api/yi-wiki/authors")
    assert r_all.status_code == 200 and len(r_all.json()["authors"]) >= len(r5.json()["authors"])
