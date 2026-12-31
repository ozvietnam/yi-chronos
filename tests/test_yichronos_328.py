# -*- coding: utf-8 -*-
"""Hồi quy YICHRONOS-328:
1. Giới hạn biên trên Pydantic `Field(ge=..., le=...)` (phản chiếu vào `openapi.json`)
   cho `CompatibleYearsRequest` và `MarriageYearsRequest` — chặn `span=999999`, `span=-5`,
   `top=-5`, `count=-5`, `scan=999`, `birth_year=-9999`, `from_year=1000` bằng `HTTP 422`.
2. `GET /api/yi-wiki/glossary/tu-vi-full`: Việt hóa `Source:` -> `Nguồn:` và `TVDSTT` -> `Tử Vi Đẩu Số Toàn Thư`.
"""
from __future__ import annotations

import sqlite3

from fastapi.testclient import TestClient

from api.main import app


def test_compatible_and_marriage_years_bounds_and_openapi() -> None:
    c = TestClient(app)
    schemas = app.openapi()["components"]["schemas"]
    cy = schemas["CompatibleYearsRequest"]["properties"]
    assert cy["birth_year"]["minimum"] == 1800 and cy["birth_year"]["maximum"] == 2200
    assert cy["span"]["minimum"] == 1 and cy["span"]["maximum"] == 100
    assert cy["top"]["minimum"] == 1 and cy["top"]["maximum"] == 50

    my = schemas["MarriageYearsRequest"]["properties"]
    assert my["count"]["minimum"] == 1 and my["count"]["maximum"] == 50
    assert my["scan"]["minimum"] == 1 and my["scan"]["maximum"] == 120
    assert any(
        isinstance(x, dict) and x.get("minimum") == 1800 and x.get("maximum") == 2200
        for x in my["from_year"].get("anyOf", [my["from_year"]])
    )

    for body in (
        {"birth_year": -9999, "span": 999999, "gender": "nam"},
        {"birth_year": 1988, "span": -5, "top": -5, "gender": "nam"},
        {"birth_year": 1988, "span": 10, "top": -5, "gender": "nam"},
    ):
        r = c.post("/api/bat-tu/compatible-years", json=body)
        assert r.status_code == 422, (body, r.status_code, r.text)

    for body in (
        {"birth_datetime_local": "1988-06-05T10:30", "gender": "nam", "count": -5},
        {"birth_datetime_local": "1988-06-05T10:30", "gender": "nam", "scan": 999},
        {"birth_datetime_local": "1988-06-05T10:30", "gender": "nam", "from_year": 1000},
    ):
        r = c.post("/api/bat-tu/marriage-years", json=body)
        assert r.status_code == 422, (body, r.status_code, r.text)


def test_tu_vi_full_glossary_vietnamizes_source_and_tvdstt(monkeypatch, tmp_path) -> None:
    import api.main as main_mod

    # Dựng DB tạm chứa 2 dòng mẫu có `Source:` và `TVDSTT` để test cả trên worktree stub
    fake_db = tmp_path / "wiki.sqlite3"
    conn = sqlite3.connect(fake_db)
    conn.execute(
        "CREATE TABLE concept_index (canonical_vi TEXT, canonical_zh TEXT, short_note TEXT, aliases TEXT, school TEXT, first_seen_corpus TEXT)"
    )
    conn.executemany(
        "INSERT INTO concept_index VALUES (?, ?, ?, ?, ?, ?)",
        [
            ("Thái Vi Phú", "太微賦", "Chủ cát hung. Source: Phú Thái Vi (TVDSTT Q.1).", "[]", "tu_vi", "corpus"),
            ("Cung Mệnh", "命宮", "Cung gốc. Source: TVDSTT Q.1 tr.50.", "[]", "tu_vi", "corpus"),
        ],
    )
    conn.commit()
    conn.close()

    orig_connect = sqlite3.connect

    def _redirect(path, *a, **kw):
        if str(path).endswith("data/yi_wiki/wiki.sqlite3"):
            return orig_connect(fake_db, *a, **kw)
        return orig_connect(path, *a, **kw)

    monkeypatch.setattr(sqlite3, "connect", _redirect)
    r = TestClient(main_mod.app).get("/api/yi-wiki/glossary/tu-vi-full")
    assert r.status_code == 200
    assert "Source:" not in r.text and "TVDSTT" not in r.text
    assert "Nguồn:" in r.text and "Tử Vi Đẩu Số Toàn Thư" in r.text
