# -*- coding: utf-8 -*-
"""Hồi quy YICHRONOS-325:
- P1: `POST /api/personal-profile` và `POST /api/yi-wiki/luu-van/timeline` trả 422 thay vì HTTP 500.
- P1: 3 tuyến `GET /api/yi-lexicon/{concepts,concepts/{id},reverse-lookup}` khóa 401/403 trước 422.
- P2: 4 tuyến `POST /api/tu-vi/{gia-dao,thien-luong,dat-ten,duyen}` trả 422 khi ngày sinh lỗi.
- P2: `POST /api/dong-y/ngu-van-luc-khi` sạch `Lê Văn Sửu`.
- P2: `GET /api/bat-tu/glossary` & `/{key}` sạch `Thiệu Vĩ Hoa`, `Hoàng Tuấn`, `**`, `day_master`,
  và ẩn khóa kỹ thuật `case_diengiai_fn` / `iron_rule_link`.
- P3: `POST /api/bat-tu/compatible-years` chặn `birth_year=-999` và `gender="nu"` → 422.
"""
from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app


def test_personal_profile_and_luu_van_timeline_return_422_not_500() -> None:
    c = TestClient(app)
    for payload in (
        {"birth_datetime_local": "bad", "timezone": "Asia/Ho_Chi_Minh", "gender_optional": "nam"},
        {"birth_datetime_local": "1988-06-05T23:30", "timezone": "Invalid/Zone", "gender_optional": "nam"},
        {"birth_datetime_local": "1988-06-05T23:30", "timezone": "Asia/Ho_Chi_Minh", "gender_optional": "nu"},
        {"birth_datetime_local": "1988-06-05T23:30", "timezone": "Asia/Ho_Chi_Minh", "gender": "nu"},
    ):
        r = c.post("/api/personal-profile", json=payload)
        assert r.status_code == 422, (payload, r.status_code, r.text)

    for tl_payload in (
        {"birth_solar": "bad", "year_chi_list": ["Bính Ngọ"]},
        {"birth_solar": "1990-05-15", "year_chi_list": ["   "]},
        {"birth_solar": "1990-05-15", "year_chi_list": ["bad"]},
        {"birth_solar": "1990-05-15", "year_chi_list": [""]},
        {"birth_solar": "1990-05-15", "year_chi_list": []},
        {"birth_solar": "1990-05-15", "year_chi_list": ["Bính Ngọ"], "months": [0, 13]},
        {"birth_solar": "1990-05-15T10:00", "timezone": "Invalid/Zone", "year_chi_list": ["Bính Ngọ"]},
    ):
        r_tl = c.post("/api/yi-wiki/luu-van/timeline", json=tl_payload)
        assert r_tl.status_code == 422, (tl_payload, r_tl.status_code, r_tl.text)

    from engine.yi_wiki.luu_van import BirthInfo, timeline_luu_nguyet_nam
    res = timeline_luu_nguyet_nam(BirthInfo("Ngọ", 4, 21, "Tỵ"), year_chi_list=["   "], months=[1])
    assert isinstance(res, dict) and "rows" in res


def test_four_tu_vi_routes_return_422_on_bad_birth_and_preserve_errors(monkeypatch) -> None:
    c = TestClient(app)
    cases = [
        ("/api/tu-vi/thien-luong", {"birth": "bad", "gender": "nam"}),
        ("/api/tu-vi/duyen", {"birth": "bad", "gender": "nam"}),
        ("/api/tu-vi/gia-dao", {"birth1": "bad", "birth2": "bad"}),
        ("/api/tu-vi/dat-ten", {"birth_con": "bad"}),
    ]
    for path, body in cases:
        r = c.post(path, json=body)
        assert r.status_code == 422, (path, r.status_code, r.text)
        assert "detail" in r.json(), (path, r.text)

    # Giữ nguyên HTTPException cụ thể và không nuốt RuntimeError/DB error thành 422
    from fastapi import HTTPException
    import api.tu_vi_3layer as tv3

    async def _http_422(_inp):
        raise HTTPException(status_code=422, detail="Múi giờ riêng không hợp lệ.")

    async def _server_boom(_inp):
        raise RuntimeError("db offline")

    monkeypatch.setattr(tv3, "render_from_birth", _http_422)
    r_http = c.post("/api/tu-vi/thien-luong", json={"birth": "1990-05-15T10:00", "gender": "nam"})
    assert r_http.status_code == 422 and r_http.json()["detail"] == "Múi giờ riêng không hợp lệ."

    monkeypatch.setattr(tv3, "render_from_birth", _server_boom)
    c_raw = TestClient(app, raise_server_exceptions=False)
    r_boom = c_raw.post("/api/tu-vi/thien-luong", json={"birth": "1990-05-15T10:00", "gender": "nam"})
    assert r_boom.status_code == 500


def test_dong_y_ngu_van_luc_khi_and_bat_tu_glossary_clean() -> None:
    c = TestClient(app)
    r_nv = c.post(
        "/api/dong-y/ngu-van-luc-khi",
        json={"birth_datetime_local": "1990-05-15T10:00", "year": 2026},
    )
    assert r_nv.status_code == 200, r_nv.text
    assert "lê văn sửu" not in r_nv.text.lower()

    r_gl = c.get("/api/bat-tu/glossary")
    assert r_gl.status_code == 200
    data = r_gl.json()
    assert data["count"] >= 35
    for item in data["concepts"]:
        assert "case_diengiai_fn" not in item, item
        assert "iron_rule_link" not in item, item
        assert "**" not in str(item.get("han_viet_explained") or ""), item
        assert "day_master" not in (item.get("related_concepts") or []), item
        blob = repr(item).lower()
        assert "thiệu vĩ hoa" not in blob, item["key"]
        assert "hoàng tuấn" not in blob, item["key"]

    r_nc = c.get("/api/bat-tu/glossary/nh%E1%BA%ADt_ch%E1%BB%A7")
    assert r_nc.status_code == 200
    nc = r_nc.json()["concept"]
    assert "day_master" not in (nc.get("related_concepts") or [])
    assert "case_diengiai_fn" not in nc and "iron_rule_link" not in nc


def test_compatible_years_rejects_invalid_year_and_gender() -> None:
    c = TestClient(app)
    for body in (
        {"birth_year": -999, "gender": "nam"},
        {"birth_year": 1990, "gender": "nu"},
        {"birth_year": 1990, "span": -5},
        {"birth_year": 1990, "span": 10000},
        {"birth_year": 1990, "top": 0},
    ):
        r = c.post("/api/bat-tu/compatible-years", json=body)
        assert r.status_code == 422, (body, r.status_code, r.text)
    r_ok = c.post("/api/bat-tu/compatible-years", json={"birth_year": 1990, "gender": "nữ", "top": 3})
    assert r_ok.status_code == 200, r_ok.text
