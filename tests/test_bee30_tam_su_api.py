# -*- coding: utf-8 -*-
"""Kiểm thử API Bee 30 — 6 Thẻ Tâm Sự Đời Thực (0-LLM, Zero-PII, công khai, biên 422)."""

from __future__ import annotations

import json
import re
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.cross_paradigm import router

_app = FastAPI()
_app.include_router(router)
_client = TestClient(_app)

_EXPECTED_IDS = [
    "mo_rong_lam_an",
    "doi_viec",
    "giu_an_toan_tien",
    "go_khuc_mac_tinh_cam",
    "huong_di_con_cai",
    "hoi_phuc_nang_luong",
]
_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")


def test_get_tam_su_6_the_cards_public_and_zero_llm() -> None:
    resp = _client.get("/api/cross-paradigm/tam-su-6-the/cards")
    assert resp.status_code == 200
    data = resp.json()
    assert data["zero_llm"] is True
    cards = data["cards"]
    assert len(cards) == 6
    assert [c["id"] for c in cards] == _EXPECTED_IDS
    for card in cards:
        assert card["title"] and card["subtitle"] and card["short_prompt"] and card["icon"]
    assert not _CJK_RE.search(json.dumps(data, ensure_ascii=False))


def test_post_tam_su_6_the_minimal_without_login_or_birth() -> None:
    resp = _client.post("/api/cross-paradigm/tam-su-6-the", json={"card_id": "hoi_phuc_nang_luong"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["zero_llm"] is True
    assert data["card"]["id"] == "hoi_phuc_nang_luong"
    assert data["tom_tat_10s"]
    assert len(data["hanh_dong_tuan_nay"]) == 3
    assert data["signals"]["luu_nguyet"]["personalized"] is False
    assert data["signals"]["than_so"]["available"] is False
    assert len(data["sources"]) >= 5
    for src in data["sources"]:
        assert src.get("book_id") and src.get("title_vi")


def test_post_tam_su_6_the_personalized_zero_pii_and_no_raw_tokens() -> None:
    payload = {
        "card_id": "mo_rong_lam_an",
        "birth_datetime_local": "1992-07-24T14:30:00",
        "gender": "nữ",
        "full_birth_name": "Nguyễn Thị Lan Anh",
        "current_name": "Lan Anh",
        "as_of_iso": "2027-02-10T09:30:00",
        "reference_year": 2027,
        "timezone": "Asia/Ho_Chi_Minh",
    }
    resp = _client.post("/api/cross-paradigm/tam-su-6-the", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["zero_llm"] is True
    assert data["reference_year"] == 2027
    assert data["reference_year_can_chi"] == "Đinh Mùi"
    assert data["signals"]["luu_nguyet"]["personalized"] is True
    assert data["signals"]["than_so"]["available"] is True

    dump = json.dumps(data, ensure_ascii=False)
    low = dump.lower()
    for pii in ("nguyễn thị lan anh", "nguyen thi lan anh", "lan anh", "1992-07-24", "1992", "14:30"):
        assert pii not in low, f"Phát hiện rò PII: {pii!r}"
    assert not _CJK_RE.search(dump)
    assert "PUBLIC_DOMAIN" not in dump
    assert "urn:yi:" not in dump
    assert "SP_" not in dump


def test_post_tam_su_6_the_accepts_date_only_and_lowercase_z() -> None:
    r_date = _client.post(
        "/api/cross-paradigm/tam-su-6-the",
        json={
            "card_id": "doi_viec",
            "birth_datetime_local": "1988-03-12",
            "as_of_iso": "2028-06-15",
            "reference_year": 2028,
        },
    )
    assert r_date.status_code == 200
    d_date = r_date.json()
    assert d_date["reference_year_can_chi"] == "Mậu Thân"
    assert d_date["signals"]["luu_nguyet"]["personalized"] is True
    assert "1988" not in json.dumps(d_date, ensure_ascii=False)

    r_z = _client.post(
        "/api/cross-paradigm/tam-su-6-the",
        json={
            "card_id": "giu_an_toan_tien",
            "birth_datetime_local": "1990-05-17T01:30:00z",
            "as_of_iso": "2027-02-10T02:00:00z",
        },
    )
    assert r_z.status_code == 200
    assert r_z.json()["zero_llm"] is True


def test_post_tam_su_6_the_rejects_invalid_inputs_politely_without_pii_echo() -> None:
    bad_cases = [
        {"card_id": "khong_ton_tai"},
        {"card_id": ""},
        {"card_id": "doi_viec", "birth_datetime_local": "1992/99/99-bi-mat"},
        {"card_id": "doi_viec", "birth_datetime_local": "1850-01-01T08:00:00"},
        {"card_id": "doi_viec", "birth_datetime_local": "2150-01-01T08:00:00"},
        {"card_id": "doi_viec", "as_of_iso": "not-a-timestamp"},
        {"card_id": "doi_viec", "timezone": "Mars/Phobos"},
        {"card_id": "doi_viec", "gender": "unknown"},
        {"card_id": "doi_viec", "reference_year": 1800},
        {"card_id": "doi_viec", "reference_year": 2200},
        {"card_id": "doi_viec", "reference_year": True},
    ]
    for bad in bad_cases:
        resp = _client.post("/api/cross-paradigm/tam-su-6-the", json=bad)
        assert resp.status_code in (400, 422), f"Mong 400/422 cho {bad}, nhận {resp.status_code}"
        text = resp.text
        assert "1992/99/99-bi-mat" not in text
        assert "1850-01-01" not in text


def test_post_tam_su_6_the_handles_rate_limit_429() -> None:
    with patch("engine.ratelimit.allow", return_value=False):
        r_cards = _client.get("/api/cross-paradigm/tam-su-6-the/cards")
        r_post = _client.post("/api/cross-paradigm/tam-su-6-the", json={"card_id": "doi_viec"})
    assert r_cards.status_code == 429
    assert r_post.status_code == 429


def test_post_tam_su_6_the_does_not_leak_pii_or_call_llm() -> None:
    import logging
    import api.cross_paradigm as mod

    logged_messages: list[str] = []

    class _CaptureHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            logged_messages.append(record.getMessage())

    handler = _CaptureHandler()
    root_logger = logging.getLogger()
    root_logger.addHandler(handler)
    try:
        resp = _client.post(
            "/api/cross-paradigm/tam-su-6-the",
            json={
                "card_id": "go_khuc_mac_tinh_cam",
                "birth_datetime_local": "1994-11-23T20:15:00",
                "full_birth_name": "Trần Minh Thư",
                "current_name": "Minh Thư",
            },
        )
        assert resp.status_code == 200
    finally:
        root_logger.removeHandler(handler)

    joined_logs = "\n".join(logged_messages).lower()
    for secret in ("trần minh thư", "minh thư", "1994-11-23", "20:15"):
        assert secret not in joined_logs
    src = open(mod.__file__, encoding="utf-8").read()
    assert "exc_info=True" not in src


def test_post_tam_su_6_the_rolls_back_clock_adr0040() -> None:
    def _call(bdt: str, tz: str) -> dict:
        resp = _client.post(
            "/api/cross-paradigm/tam-su-6-the",
            json={
                "card_id": "mo_rong_lam_an",
                "birth_datetime_local": bdt,
                "gender": "nam",
                "as_of_iso": "2027-02-10T09:30:00",
                "timezone": tz,
            },
        )
        assert resp.status_code == 200
        body = resp.json()
        body.pop("elapsed_ms", None)
        return body

    saigon = _call("1970-06-15T07:30:00", "Etc/GMT-8")
    bangkok = _call("1970-06-15T06:30:00", "Asia/Bangkok")
    hanoi = _call("1970-06-15T07:30:00", "Etc/GMT-7")
    assert saigon == bangkok
    assert saigon != hanoi

