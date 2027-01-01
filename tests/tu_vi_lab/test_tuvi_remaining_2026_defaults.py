"""Khóa mặc định năm âm lịch động cho GET /luu-nguyet, POST /van-han và TuViAnalyzer.run_all."""
from __future__ import annotations

from datetime import datetime as _dt

from fastapi.testclient import TestClient

from api.main import app
import api.tu_vi_routes as routes
import engine.tu_vi.analyzer as az
import engine.tu_vi.from_birth as FB


def _pin_vn_now(monkeypatch, iso_str: str) -> None:
    fixed = _dt.fromisoformat(iso_str)
    monkeypatch.setattr(FB, "_bay_gio_vn", lambda: fixed)


def test_get_luu_nguyet_defaults_follow_lunar_year(monkeypatch) -> None:
    client = TestClient(app)

    _pin_vn_now(monkeypatch, "2027-01-01T10:00")
    r_pre = client.get("/api/tu-vi/luu-nguyet", params={"at": "1990-05-15T10:00"})
    assert r_pre.status_code == 200
    yrs_pre = [y["year"] for y in r_pre.json()["years"]]
    assert yrs_pre == [2026, 2027, 2028, 2029, 2030, 2031]

    _pin_vn_now(monkeypatch, "2027-02-07T10:00")
    r_post = client.get("/api/tu-vi/luu-nguyet", params={"at": "1990-05-15T10:00"})
    assert r_post.status_code == 200
    yrs_post = [y["year"] for y in r_post.json()["years"]]
    assert yrs_post == [2027, 2028, 2029, 2030, 2031, 2032]


def test_van_han_defaults_follow_lunar_year(monkeypatch) -> None:
    from engine.tu_vi import van_han as vh

    calls = []
    monkeypatch.setattr(vh, "life_arc", lambda _p, s, e, buoc="dai_van": (calls.append(("arc", s, e)) or {}))
    monkeypatch.setattr(vh, "luu_nguyet_overview", lambda _ls, y: (calls.append(("lgn", y)) or {}))
    monkeypatch.setattr(vh, "luu_nien_overview", lambda _ls, s, e: (calls.append(("ln", s, e)) or {}))
    monkeypatch.setattr(FB, "cast_la_so_from_birth", lambda **_kw: {})

    client = TestClient(app)
    app.dependency_overrides[routes.require_caller] = lambda: {"role": "owner", "id": "test"}
    try:
        _pin_vn_now(monkeypatch, "2027-01-01T10:00")
        assert client.post("/api/tu-vi/van-han", json={"birth_datetime_local": "1990-05-15T10:00", "gender": "nam", "tang": "life_arc"}).status_code == 200
        assert client.post("/api/tu-vi/van-han", json={"birth_datetime_local": "1990-05-15T10:00", "gender": "nam", "tang": "luu_nguyet_overview"}).status_code == 200
        assert client.post("/api/tu-vi/van-han", json={"birth_datetime_local": "1990-05-15T10:00", "gender": "nam", "tang": "luu_nien_overview"}).status_code == 200

        _pin_vn_now(monkeypatch, "2027-02-07T10:00")
        assert client.post("/api/tu-vi/van-han", json={"birth_datetime_local": "1990-05-15T10:00", "gender": "nam", "tang": "life_arc"}).status_code == 200
        assert client.post("/api/tu-vi/van-han", json={"birth_datetime_local": "1990-05-15T10:00", "gender": "nam", "tang": "luu_nguyet_overview"}).status_code == 200
        assert client.post("/api/tu-vi/van-han", json={"birth_datetime_local": "1990-05-15T10:00", "gender": "nam", "tang": "luu_nien_overview"}).status_code == 200
    finally:
        app.dependency_overrides.pop(routes.require_caller, None)

    assert calls == [
        ("arc", 2026, 2030), ("lgn", 2026), ("ln", 2026, 2030),
        ("arc", 2027, 2031), ("lgn", 2027), ("ln", 2027, 2031),
    ]


def test_analyzer_run_all_defaults_follow_lunar_year(monkeypatch) -> None:
    seen = {}
    obj = object.__new__(az.TuViAnalyzer)
    obj.person = type("P", (), {"person_key": "synthetic"})()
    obj.discover_cach_cuc = lambda: {}
    obj.dai_van_annotate = lambda: {}
    obj.luu_nien = lambda s, e: (seen.update(ln=(s, e)) or {})
    obj.luu_nguyet = lambda y: (seen.update(lgn=y) or {})
    obj.phu_match = lambda: {}
    obj.cung_reading = lambda: {}
    obj.phu_reading = lambda _n: {}

    _pin_vn_now(monkeypatch, "2027-02-07T10:00")
    obj.run_all()
    assert seen == {"ln": (2027, 2031), "lgn": 2027}
