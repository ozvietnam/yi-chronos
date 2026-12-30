# -*- coding: utf-8 -*-
"""Regression tests for QA Ca 303c: early-Zi lunar note & Vietnamese report_markdown."""
from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app

_CLIENT = TestClient(app)


def test_calendar_convert_early_zi_explains_shift() -> None:
    r = _CLIENT.post(
        "/api/calendar-convert",
        json={"datetime_local": "1990-05-15T23:30", "source_calendar": "solar", "timezone": "Asia/Ho_Chi_Minh"},
    )
    assert r.status_code == 200, (r.status_code, r.text)
    d = r.json()
    assert d.get("early_zi_lunar_date") == "22/04/1990"
    assert "Âm lịch dân sự" in d.get("early_zi_note", "")
    assert "Tý sớm" in d.get("early_zi_note", "")


def test_calendar_convert_daytime_omits_early_zi_note() -> None:
    r = _CLIENT.post(
        "/api/calendar-convert",
        json={"datetime_local": "1990-05-15T08:30", "source_calendar": "solar", "timezone": "Asia/Ho_Chi_Minh"},
    )
    assert r.status_code == 200
    assert "early_zi_note" not in r.json()


def test_compare_basic_report_markdown_vietnamese() -> None:
    r = _CLIENT.post(
        "/api/compare-basic",
        json={"birth_datetime_local": "1990-05-15T23:30", "timezone": "Asia/Ho_Chi_Minh", "location_ref": "HN"},
    )
    assert r.status_code == 200, (r.status_code, r.text)
    md = r.json()["report_markdown"]
    assert "Hệ quy chiếu:" in md
    assert "Ruleset:" not in md
    assert "bac_phai_v1" not in md
    assert "[matched]" not in md
    assert "[unknown]" not in md
    assert "[Khớp]" in md
