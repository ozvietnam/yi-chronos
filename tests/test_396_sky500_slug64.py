# -*- coding: utf-8 -*-
"""Hồi quy Ca 396 (Wave 51):
- Chặn HTTP 500 trên `GET /api/sky-now` → 422 tiếng Việt sạch.
- `POST /api/bat-tu/khong-gio-sinh` trả 422 tiếng Việt sạch (không rò "must be in range").
- `POST /api/bat-tu/profile-derived` và `POST /api/dong-y/ngu-van-luc-khi` chặn `gender="khac"` → 422.
- Chặn `birth_year=-5` / `year=-5` / `current_age=-5` → 422 trên các tuyến liên quan.
- 64/64 slug duy nhất cho Kinh Dịch (`#1 kien`, `#12 bi`, `#22 bi-son-hoa`, `#39 kien-thuy-son`).
- `KinhDichBrowser.vue` không còn nhãn dịch giả "Ngô Tất Tố".
"""
from __future__ import annotations

import unicodedata
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app

_ROOT = Path(__file__).resolve().parents[1]
_CLIENT = TestClient(app, raise_server_exceptions=False)


def test_sky_now_invalid_at_returns_422_clean_vi() -> None:
    for bad_at in (
        "2026-02-29T10:30:00Z",
        "bad",
        "   ",
        "0001-01-01T00:00:00Z",
    ):
        r = _CLIENT.get("/api/sky-now", params={"at": bad_at})
        assert r.status_code == 422, (bad_at, r.status_code, r.text)
        detail = str(r.json().get("detail", ""))
        assert detail, bad_at
        low = detail.lower()
        assert "must be in range" not in low, detail
        assert "invalid isoformat" not in low, detail
        assert "traceback" not in low, detail


def test_khong_gio_sinh_invalid_returns_422_clean_vi() -> None:
    for payload in (
        {"birth_date": "2026-02-29", "gender": "nam"},
        {"birth_date": "bad", "gender": "nam"},
        {"birth_date": "1990-03-14", "gender": "nam", "timezone": "Mars/Olympus"},
        {"birth_date": "1990-03-14", "gender": "khac"},
        {"birth_date": "0001-01-01", "gender": "nam"},
    ):
        r = _CLIENT.post("/api/bat-tu/khong-gio-sinh", json=payload)
        assert r.status_code == 422, (payload, r.status_code, r.text)
        low = r.text.lower()
        assert "must be in range" not in low, r.text
        assert "gender must be" not in low, r.text
        assert "traceback" not in low, r.text


def test_gender_and_negative_year_age_guards() -> None:
    nu_nfd = unicodedata.normalize("NFD", "nữ")

    # profile-derived
    assert _CLIENT.post(
        "/api/bat-tu/profile-derived", json={"birth_year": 1990, "gender": "khac"}
    ).status_code == 422
    assert _CLIENT.post(
        "/api/bat-tu/profile-derived", json={"birth_year": -5, "gender": "nam"}
    ).status_code == 422
    for ok_g in ("nam", "nữ", "nu", nu_nfd, "female", "male"):
        r = _CLIENT.post("/api/bat-tu/profile-derived", json={"birth_year": 1990, "gender": ok_g})
        assert r.status_code == 200, (ok_g, r.status_code, r.text)

    # dong-y/ngu-van-luc-khi
    assert _CLIENT.post(
        "/api/dong-y/ngu-van-luc-khi",
        json={"birth_datetime_local": "1990-05-15T10:00", "gender": "khac", "year": 2026},
    ).status_code == 422
    assert _CLIENT.post(
        "/api/dong-y/ngu-van-luc-khi",
        json={"birth_datetime_local": "1990-05-15T10:00", "gender": "nam", "year": -5},
    ).status_code == 422
    for ok_g in ("nam", "nữ", "nu", nu_nfd, "female", "male"):
        r = _CLIENT.post(
            "/api/dong-y/ngu-van-luc-khi",
            json={"birth_datetime_local": "1990-05-15T10:00", "gender": ok_g, "year": 2026},
        )
        assert r.status_code == 200, (ok_g, r.status_code, r.text)

    # current_age=-5
    for path in (
        "/api/bat-tu/luan-giai",
        "/api/bat-tu/luu-nien",
        "/api/ha-lac/luan-giai",
        "/api/bat-tu/suc-khoe-sau",
        "/api/bat-tu/bao-menh-pdf",
    ):
        r = _CLIENT.post(
            path,
            json={"birth_datetime_local": "1990-05-15T10:00", "gender": "nam", "current_age": -5},
        )
        assert r.status_code == 422, (path, r.status_code, r.text)


def test_64_hexagram_slugs_unique_and_resolvable() -> None:
    from core.yi64.slugs import slug_table

    core_slugs = slug_table()
    assert len(core_slugs) == 64
    assert len(set(core_slugs.values())) == 64

    r_list = _CLIENT.get("/api/yi-wiki/kinh-dich/list")
    assert r_list.status_code == 200, r_list.text
    hexagrams = r_list.json()["hexagrams"]
    assert len(hexagrams) == 64
    slugs = [h["slug"] for h in hexagrams]
    assert len(set(slugs)) == 64

    by_num = {h["number"]: h for h in hexagrams}
    assert by_num[1]["slug"] == "kien"
    assert by_num[12]["slug"] == "bi"
    assert by_num[22]["slug"] == "bi-son-hoa"
    assert by_num[39]["slug"] == "kien-thuy-son"

    for h in hexagrams:
        r_slug = _CLIENT.get(f"/api/yi-wiki/kinh-dich/que/{h['slug']}")
        assert r_slug.status_code == 200, (h["number"], h["slug"], r_slug.status_code)
        j = r_slug.json()
        assert j["number"] == h["number"], (h, j.get("number"))
        assert j["slug"] == h["slug"]
        assert j["body_markdown"].strip(), h["slug"]

    for num, expected_slug, expected_name in (
        (1, "kien", "Kiền"),
        (12, "bi", "Bĩ"),
        (22, "bi-son-hoa", "Bí"),
        (39, "kien-thuy-son", "Kiển"),
    ):
        r_num = _CLIENT.get(f"/api/yi-wiki/kinh-dich/que/{num}")
        assert r_num.status_code == 200
        j = r_num.json()
        assert j["number"] == num
        assert j["slug"] == expected_slug
        assert j["name_vi"] == expected_name


def test_kinh_dich_browser_no_ngo_tat_to() -> None:
    vue_path = _ROOT / "client/webapp/src/components/wiki/KinhDichBrowser.vue"
    content = vue_path.read_text(encoding="utf-8")
    assert "Ngô Tất Tố" not in content
