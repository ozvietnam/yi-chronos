# -*- coding: utf-8 -*-
"""Regression tests for QA Ca 303: 2 P0 (manifest auth + founder placeholder) + 2 P1 HTTP 500 + P2 copy."""
from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app

_ROOT = Path(__file__).resolve().parents[1]
_CLIENT = TestClient(app)


def test_get_manifest_requires_owner() -> None:
    r = _CLIENT.get("/api/yi-hermes/context/manifest")
    assert r.status_code in (401, 403), r.status_code


def test_calendar_convert_empty_returns_422_not_500() -> None:
    r = _CLIENT.post(
        "/api/calendar-convert",
        json={"datetime_local": "", "source_calendar": "solar", "timezone": "Asia/Ho_Chi_Minh"},
    )
    assert r.status_code == 422, (r.status_code, r.text)


def test_calendar_convert_invalid_format_returns_422() -> None:
    r = _CLIENT.post(
        "/api/calendar-convert",
        json={"datetime_local": "not-a-date", "source_calendar": "solar", "timezone": "Asia/Ho_Chi_Minh"},
    )
    assert r.status_code == 422, (r.status_code, r.text)


def test_compare_basic_empty_returns_422_not_500() -> None:
    r = _CLIENT.post(
        "/api/compare-basic",
        json={"birth_datetime_local": "", "timezone": "Asia/Ho_Chi_Minh", "location_ref": "HN"},
    )
    assert r.status_code == 422, (r.status_code, r.text)


def test_compare_basic_whitespace_padded_returns_200() -> None:
    r = _CLIENT.post(
        "/api/compare-basic",
        json={"birth_datetime_local": " 1990-05-15T08:30 ", "timezone": "Asia/Ho_Chi_Minh", "location_ref": "HN"},
    )
    assert r.status_code == 200, (r.status_code, r.text)


def test_ha_lac_empty_birth_returns_422_not_500() -> None:
    payload = {"birth_datetime_local": "", "timezone": "Asia/Ho_Chi_Minh", "gender": "unknown"}
    assert _CLIENT.post("/api/ha-lac/luan-giai", json=payload).status_code == 422
    assert _CLIENT.post("/api/dong-y/ha-lac-tat-ach", json={**payload, "year": 2026}).status_code == 422


def test_ha_lac_accepts_nu_without_500() -> None:
    payload = {
        "birth_datetime_local": "1990-05-15T08:30",
        "timezone": "Asia/Ho_Chi_Minh",
        "gender": "nu",
    }
    r1 = _CLIENT.post("/api/ha-lac/luan-giai", json=payload)
    assert r1.status_code == 200, (r1.status_code, r1.text)
    r2 = _CLIENT.post("/api/dong-y/ha-lac-tat-ach", json={**payload, "year": 2026})
    assert r2.status_code == 200, (r2.status_code, r2.text)


def test_ha_lac_invalid_gender_returns_422() -> None:
    payload = {
        "birth_datetime_local": "1990-05-15T08:30",
        "timezone": "Asia/Ho_Chi_Minh",
        "gender": "unknown",
    }
    r1 = _CLIENT.post("/api/ha-lac/luan-giai", json=payload)
    assert r1.status_code == 422, r1.status_code
    r2 = _CLIENT.post("/api/dong-y/ha-lac-tat-ach", json={**payload, "year": 2026})
    assert r2.status_code == 422, r2.status_code


def test_privacy_and_gieo_duyen_copy_clean() -> None:
    personal = (_ROOT / "client/webapp/src/components/PersonalResonance.vue").read_text(encoding="utf-8")
    assert "Lại Minh Thắng" not in personal
    assert "statusLabel(" in personal

    store = (_ROOT / "client/webapp/src/stores/tuviPersonStore.js").read_text(encoding="utf-8")
    assert "anh (Founder)" not in store

    gd = (_ROOT / "client/webapp/src/content/gieo-duyen.md").read_text(encoding="utf-8")
    assert "paradigm" not in gd.lower()
    assert "YI-Chronos" not in gd


def test_qa303d_wiki_concepts_filter_strips_internal_rows_and_notes() -> None:
    from engine.yi_wiki.store import filter_public_concepts

    sample = [
        {"id": 9093, "vi": "Iron Rule cross-link — Lam_Ham", "note": "Cross-link Iron Rule project: commit message đẹp"},
        {"id": 9095, "vi": "Iron Rule cross-link — FOUNDER_Tiet_TT_hao1", "note": "FOUNDER_Tiet_TT_hao1"},
        {"id": 9159, "vi": "Chủ đề catalog — Vị Tế (quẻ 64)", "first_seen_corpus": "catalog-64", "note": "x"},
        {"id": 8459, "canonical_vi": "Học Năng", "short_note": "Tác giả Hà Lạc. Là source chính cho engine engine/ha_lac/ trong YI-CHRONOS. Rất hay."},
        {"id": 1001, "canonical_vi": "Cung Mệnh", "short_note": "Cung gốc lập lá số (Iron Rule #4)."},
    ]
    clean = filter_public_concepts(sample)
    assert [c.get("canonical_vi") or c.get("vi") for c in clean] == ["Học Năng", "Cung Mệnh"]
    assert clean[0]["short_note"] == "Tác giả Hà Lạc. Rất hay."
    assert clean[1]["short_note"] == "Cung gốc lập lá số."
    blob = str(clean)
    for bad in ("Iron Rule", "FOUNDER_", "commit message", "engine/", "YI-CHRONOS", "Chủ đề catalog", "cross-link"):
        assert bad not in blob, bad
