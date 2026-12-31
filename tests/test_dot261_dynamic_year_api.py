# -*- coding: utf-8 -*-
"""API tests cho Đợt 261: mặc định năm động (VN) trên Hoàng Cực & Phong Thủy Phi Tinh."""
from __future__ import annotations

from datetime import datetime as _RealDatetime
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api import hoang_cuc, phong_thuy_routes

_app = FastAPI()
_app.include_router(hoang_cuc.router)
_app.include_router(phong_thuy_routes.router)
_client = TestClient(_app)


def test_hoang_cuc_and_phi_tinh_default_year_dynamic() -> None:
    captured: dict[str, object] = {}

    def _fake_strip(birth: int, now: int) -> str:
        captured["strip_now"] = now
        return f"<svg><text>{now}</text></svg>"

    def _fake_do_nam(birth: str, gender: str, year: int, tz: str) -> str:
        captured["do_nam_year"] = year
        return f"<svg><text>{year}</text></svg>"

    def _fake_phi_tinh(year: int, solar_month: int) -> dict[str, object]:
        captured["phi_tinh_year"] = year
        return {"year": year, "solar_month": solar_month}

    with (
        patch.object(hoang_cuc, "_current_year_vn", return_value=2027),
        patch.object(hoang_cuc, "nam_que_strip_svg", side_effect=_fake_strip),
        patch("engine.tu_vi.do_nam_svg.do_nam_svg", side_effect=_fake_do_nam),
        patch("engine.phong_thuy.phi_tinh_chart", side_effect=_fake_phi_tinh),
    ):
        r1 = _client.get("/api/hoang-cuc/nam-que-strip.svg", params={"birth": 1990})
        assert r1.status_code == 200
        assert captured["strip_now"] == 2027

        r2 = _client.get("/api/hoang-cuc/do-nam.svg", params={"birth": "1990-05-10 08:30"})
        assert r2.status_code == 200
        assert captured["do_nam_year"] == 2027

        # Explicit year vẫn được tôn trọng
        r3 = _client.get("/api/hoang-cuc/nam-que-strip.svg", params={"birth": 1990, "now": 2026})
        assert r3.status_code == 200
        assert captured["strip_now"] == 2026

        # Phi Tinh với explicit year (giữ ràng buộc ge/le)
        r4 = _client.get("/api/phong-thuy/phi-tinh", params={"year": 2026, "solar_month": 2})
        assert r4.status_code == 200
        assert captured["phi_tinh_year"] == 2026
        assert _client.get("/api/phong-thuy/phi-tinh", params={"year": 1800}).status_code == 422

        # Ràng buộc biên ge/le trên Hoàng Cực SVG
        assert _client.get("/api/hoang-cuc/nam-que-strip.svg", params={"birth": 1990, "now": 1800}).status_code == 422
        assert _client.get("/api/hoang-cuc/nam-que-strip.svg", params={"birth": 1990, "now": 2201}).status_code == 422
        assert _client.get("/api/hoang-cuc/do-nam.svg", params={"birth": "1990-05-10 08:30", "year": 1800}).status_code == 422
        assert _client.get("/api/hoang-cuc/do-nam.svg", params={"birth": "1990-05-10 08:30", "year": 2200}).status_code == 422

    # Khi không truyền year, Phi Tinh lấy năm VN động đúng 2027 khi giả lập đồng hồ sang 2027
    class _FakeDatetime2027(_RealDatetime):
        @classmethod
        def now(cls, tz=None):
            return _RealDatetime(2027, 2, 6, 3, 0, tzinfo=tz)

    with patch.object(phong_thuy_routes, "datetime", _FakeDatetime2027):
        r5 = _client.get("/api/phong-thuy/phi-tinh", params={"solar_month": 1})
        assert r5.status_code == 200
        assert r5.json()["status"] == "ok"
        assert r5.json()["year"] == 2027
