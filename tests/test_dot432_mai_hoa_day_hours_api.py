# -*- coding: utf-8 -*-
"""Kiểm thử API GET /api/mai-hoa/day-hours (Đợt 432, v3-roadmap #13/#20)."""
from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app

_client = TestClient(app)


def test_mai_hoa_day_hours_returns_12_branches_deterministically() -> None:
    r1 = _client.get("/api/mai-hoa/day-hours", params={"date": "2027-02-06", "timezone": "Asia/Ho_Chi_Minh"})
    r2 = _client.get("/api/mai-hoa/day-hours", params={"date": "2027-02-06", "timezone": "Asia/Ho_Chi_Minh"})
    assert r1.status_code == 200
    assert r1.json() == r2.json()
    body = r1.json()
    assert body["status"] == "ok"
    assert body["date"] == "2027-02-06"
    assert body["timezone"] == "Asia/Ho_Chi_Minh"
    hours = body["hours"]
    assert len(hours) == 12
    assert [h["hour_branch"] for h in hours] == [
        "Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ",
        "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi",
    ]
    for h in hours:
        assert 1 <= h["moving_line"] <= 6
        assert h["chanh"]["name_vi"]
        assert h["ho"]["name_vi"]
        assert h["bien"]["name_vi"]
        assert h["the_dung_relation"]["summary_vi"]

    ny = _client.get("/api/mai-hoa/day-hours", params={"date": "2027-02-06", "timezone": "America/New_York"})
    assert ny.status_code == 200
    assert ny.json()["timezone"] == "America/New_York"
    assert len(ny.json()["hours"]) == 12


def test_mai_hoa_day_hours_rejects_bad_date_and_timezone() -> None:
    for bad in ("2027-02-30", "06-02-2027", "invalid", ""):
        res = _client.get("/api/mai-hoa/day-hours", params={"date": bad})
        assert res.status_code == 422, (bad, res.status_code)
    bad_tz = _client.get("/api/mai-hoa/day-hours", params={"date": "2027-02-06", "timezone": "Mars/Olympus"})
    assert bad_tz.status_code == 422
