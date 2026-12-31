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
    import time
    from engine.yi_wiki.store import clean_public_concept_note, filter_public_concepts

    sample = [
        {"id": 9093, "vi": "Iron Rule cross-link — Lam_Ham", "note": "Cross-link Iron Rule project: commit message đẹp"},
        {"id": 9095, "vi": "Iron Rule cross-link — FOUNDER_Tiet_TT_hao1", "note": "FOUNDER_Tiet_TT_hao1"},
        {"id": 9159, "vi": "Chủ đề catalog — Vị Tế (quẻ 64)", "first_seen_corpus": "catalog-64", "note": "x"},
        {"id": 9122, "vi": "Case study — PBC paradigm 'TRÌ CỔ'", "note": "abc"},
        {"id": 9999, "vi": "Khái niệm rỗng sau lọc", "note": "Cross-link nội bộ"},
        {
            "id": 8459,
            "canonical_vi": "Học Năng",
            "category": "paradigm",
            "tags_json": '["ha-lac", "paradigm"]',
            "aliases": '["Học Năng", "tu-vi-vi-te-paradigm"]',
            "short_note": "Tác giả Hà Lạc. Là source chính cho engine engine/ha_lac/ trong YI-CHRONOS. Rất hay.",
        },
        {"id": 1001, "canonical_vi": "Cung Mệnh", "short_note": "Cung gốc lập lá số (Iron Rule #4)."},
    ]
    clean = filter_public_concepts(sample)
    assert [c.get("canonical_vi") or c.get("vi") for c in clean] == ["Học Năng", "Cung Mệnh"]
    assert clean[0]["short_note"] == "Tác giả Hà Lạc. Rất hay."
    assert clean[0]["category"] == "nguyên lý"
    assert "paradigm" not in clean[0]["tags_json"]
    assert "paradigm" not in clean[0]["aliases"]
    assert clean[1]["short_note"] == "Cung gốc lập lá số."
    assert clean_public_concept_note("Câu sạch ... không bị đổi!") == "Câu sạch ... không bị đổi!"
    t0 = time.perf_counter()
    assert clean_public_concept_note("a" * 40000) == "a" * 40000
    assert (time.perf_counter() - t0) < 0.2
    blob = str(clean)
    for bad in ("Iron Rule", "FOUNDER_", "commit message", "engine/", "YI-CHRONOS", "Chủ đề catalog", "cross-link", "paradigm"):
        assert bad not in blob, bad


def test_van_trong_van_and_gps_bad_inputs_return_422() -> None:
    r1 = _CLIENT.get("/api/van-trong-van", params={"birth_datetime_local": "1990-05-15T08:30", "start_date": "not-a-date"})
    assert r1.status_code == 422, r1.text
    r2 = _CLIENT.get("/api/van-trong-van", params={"birth_datetime_local": "1990-05-15T08:30", "timezone": "Mars/Phobos"})
    assert r2.status_code == 422, r2.text
    r3 = _CLIENT.get("/api/van-trong-van", params={"birth_datetime_local": "1990-05-15T08:30", "span_days": 0})
    assert r3.status_code == 422, r3.text
    r4 = _CLIENT.post("/api/van-trong-van-with-family", json={"birth_datetime_local": "1990-05-15T08:30", "start_date": "bad", "span_days": 7})
    assert r4.status_code == 422, r4.text
    r5 = _CLIENT.post("/api/van-trong-van-with-family", json={"birth_datetime_local": "1990-05-15T08:30", "span_days": "abc"})
    assert r5.status_code == 422, r5.text
    r6 = _CLIENT.post("/api/gps-day-with-family", json={"birth_datetime_local": "1990-05-15T08:30", "target_date": "bad"})
    assert r6.status_code == 422, r6.text
    r7 = _CLIENT.post("/api/gps-pre-register-with-family", json={"birth_datetime_local": "1990-05-15T08:30", "target_date": "bad"})
    assert r7.status_code == 401, r7.text
    r_ok = _CLIENT.get("/api/van-trong-van", params={"birth_datetime_local": "1990-05-15T08:30", "start_date": "2026-12-31", "span_days": 3})
    assert r_ok.status_code == 200, r_ok.text
    # Kiểm tra các biên P1/P2 từ kiểm toán V1 (#574)
    for bad_members in (
        "oops",
        [123],
        [{"role": "spouse"}],
        [{"role": "spouse", "birth_year": "abc"}],
        [{"role": "spouse", "birth_year": True}],
        [{"role": [], "birth_year": 1990}],
        [{"role": "spouse", "birth_year": 1990, "birth_datetime_local": "bad"}],
        [{"role": "spouse", "birth_year": 1990, "birth_datetime_local": "1990-01-01T08:00", "timezone": "Mars/Phobos"}],
    ):
        rm = _CLIENT.post("/api/van-trong-van-with-family", json={"birth_datetime_local": "1990-05-15T08:30", "members": bad_members})
        assert rm.status_code == 422, (bad_members, rm.status_code, rm.text)
    assert _CLIENT.post("/api/van-trong-van-with-family", json={"birth_datetime_local": "1990-05-15T08:30", "span_days": True}).status_code == 422
    assert _CLIENT.post("/api/van-trong-van-with-family", json={"birth_datetime_local": "1990-05-15T08:30", "span_days": 1.5}).status_code == 422
    assert _CLIENT.post("/api/gps-day-with-family", json={"birth_datetime_local": "1990-05-15T08:30", "target_date": "2026-12-31", "min_score": True}).status_code == 422
    assert _CLIENT.post("/api/gps-day-with-family", json={"birth_datetime_local": "1990-05-15T08:30", "target_date": "2026-12-31", "min_score": -1}).status_code == 422
    assert _CLIENT.get("/api/van-trong-van", params={"birth_datetime_local": "1990-05-15T08:30", "start_date": "9999-12-31", "span_days": 3}).status_code == 422
    assert _CLIENT.get("/api/van-trong-van", params={"birth_datetime_local": "0001-01-01T00:00"}).status_code == 422
    assert _CLIENT.post("/api/gps-day-with-family", json={"birth_datetime_local": "1990-05-15T08:30", "target_date": "9999-12-31"}).status_code == 422
    r_tz_ws = _CLIENT.get("/api/van-trong-van", params={"birth_datetime_local": "1990-05-15T08:30", "timezone": "   ", "span_days": 1})
    assert r_tz_ws.status_code == 200 and r_tz_ws.json().get("timezone") == "Asia/Ho_Chi_Minh"
    r_aware = _CLIENT.get("/api/van-trong-van", params={"birth_datetime_local": "1990-05-15T08:30", "start_date": "2026-12-31T23:59Z", "timezone": "Asia/Ho_Chi_Minh", "span_days": 1})
    assert r_aware.status_code == 200 and r_aware.json()["days"][0]["date_local"] == "2027-01-01", r_aware.json()["days"][0]


def test_qa303e_12_endpoints_bad_date_return_422() -> None:
    for path, params in (
        ("/api/natal-universe", {"at": "bad"}),
        ("/api/transit-hits", {"birth_at": "bad"}),
        ("/api/progressed-chart", {"birth_at": "bad", "at_age": 38}),
        ("/api/lunar-returns", {"birth_at": "bad"}),
        ("/api/eclipses", {"birth_at": "bad"}),
        ("/api/solar-returns", {"birth_at": "bad"}),
        ("/api/life-timeline", {"birth_at": "bad"}),
        ("/api/personal-quai", {"birth_datetime_local": "bad"}),
    ):
        r = _CLIENT.get(path, params=params)
        assert r.status_code == 422, (path, r.status_code, r.text)

    for path, payload in (
        ("/api/dong-y/full", {"birth_datetime_local": ""}),
        ("/api/dong-y/full", {"birth_datetime_local": "bad"}),
        ("/api/than-so/cast", {"name": "An", "birth_date": ""}),
        ("/api/than-so/cast", {"name": "An", "birth_date": "bad"}),
        ("/api/than-so/compatibility", {"name_a": "An", "birth_date_a": "bad", "name_b": "Binh", "birth_date_b": "1990-01-01"}),
        ("/api/than-so/report-pdf", {"name": "An", "birth_date": "bad"}),
        (
            "/api/than-so/compatibility-pdf",
            {"name_a": "An", "birth_date_a": "bad", "name_b": "Binh", "birth_date_b": "1990-01-01"},
        ),
        ("/api/bat-tu/luan-giai-soi-nhieu-sach", {"birth_datetime_local": "bad"}),
        ("/api/bat-tu/luan-giai-soi-nhieu-sach", {"birth_datetime_local": "1990-05-15T08:30", "timezone": "Mars/Phobos"}),
    ):
        r = _CLIENT.post(path, json=payload)
        assert r.status_code == 422, (path, payload, r.status_code, r.text)
    assert _CLIENT.post("/api/gps-pre-register", json={"birth_datetime_local": "1990-05-15T08:30", "target_date": "bad"}).status_code == 401
    # Biên OverflowError / EphemerisRangeError / DoS count / span_years / at_age (#589 V2)
    for path, params in (
        ("/api/transit-hits", {"birth_at": "9999-12-31T23:59-07:00"}),
        ("/api/transit-hits", {"birth_at": "0001-01-01T00:00+07:00"}),
        ("/api/transit-hits", {"birth_at": "9999-12-31T23:59Z"}),
        ("/api/transit-hits", {"birth_at": "1990-05-15T08:30Z", "span_years": 999}),
        ("/api/transit-hits", {"birth_at": "1990-05-15T08:30Z", "span_years": 0}),
        ("/api/progressed-chart", {"birth_at": "9999-12-31T23:59Z", "at_age": 10}),
        ("/api/progressed-chart", {"birth_at": "1990-05-15T08:30Z", "at_age": 9999}),
        ("/api/progressed-chart", {"birth_at": "1990-05-15T08:30Z", "at_age": -1}),
        ("/api/lunar-returns", {"birth_at": "1990-05-15T08:30Z", "count": 999}),
        ("/api/lunar-returns", {"birth_at": "1990-05-15T08:30Z", "count": -5}),
        ("/api/lunar-returns", {"birth_at": "1990-05-15T08:30Z", "from_at": "9999-12-31T23:59Z"}),
        ("/api/eclipses", {"birth_at": "0001-01-01T00:00"}),
        ("/api/solar-returns", {"birth_at": "9999-12-31T23:59Z"}),
        ("/api/life-timeline", {"birth_at": "9999-12-31T23:59Z"}),
        ("/api/solar-arc-hits", {"birth_at": "9999-12-31T23:59Z"}),
        ("/api/progressed-moon-timeline", {"birth_at": "9999-12-31T23:59Z"}),
        ("/api/gps-day", {"birth_datetime_local": "1990-05-15T08:30", "target_date": "bad"}),
    ):
        r = _CLIENT.get(path, params=params)
        assert r.status_code == 422, (path, params, r.status_code, r.text)
