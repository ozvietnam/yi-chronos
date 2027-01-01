# -*- coding: utf-8 -*-
"""Hồi quy Ca 375: sạch 'Nô Bộc' ở /api/gio-sinh/tim và sạch '**Cha**' markdown thô ở bat-tu/luc-than."""
from __future__ import annotations

from fastapi.testclient import TestClient

from api.gio_sinh import _sanitize_gio_sinh_public


def test_gio_sinh_sanitize_no_boc_to_cong_su() -> None:
    payload = {"ung_vien": [{"ma": "dan", "nhi_hop": "Nô Bộc"}]}
    cleaned = _sanitize_gio_sinh_public(payload)
    assert cleaned["ung_vien"][0]["nhi_hop"] == "Cộng sự"


def test_gio_sinh_tim_http_no_no_boc() -> None:
    from api.main import app

    client = TestClient(app)
    r = client.post(
        "/api/gio-sinh/tim",
        json={"ngay": "1968-05-15", "gioi": "nam", "mien": "nam", "biet": {"kieu": "khong"}},
    )
    assert r.status_code == 200, r.text
    assert "Nô Bộc" not in r.text
    assert any(u.get("nhi_hop") == "Cộng sự" for u in r.json().get("ung_vien") or [])


def test_luc_than_narrative_no_raw_markdown_stars() -> None:
    from engine.bat_tu import cast_bat_tu
    from engine.bat_tu.luc_than import analyze_luc_than

    for gender in ("nam", "nữ"):
        chart = cast_bat_tu(
            birth_datetime_local="1990-03-15T08:00",
            timezone="Asia/Ho_Chi_Minh",
            gender=gender,
        )
        res = analyze_luc_than(chart)
        assert len(res["relations"]) == 5
        for rel in res["relations"]:
            assert "**" not in rel["narrative"], rel["narrative"]
