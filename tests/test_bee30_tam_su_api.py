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

    # Năm 1965: giữ đúng quy đổi ADR-0040 (không bị ZoneInfo('Asia/Ho_Chi_Minh') lịch sử +08:00 hoàn tác)
    sg_1965 = _call("1965-06-15T07:30:00", "Etc/GMT-8")
    bkk_1965 = _call("1965-06-15T06:30:00", "Asia/Bangkok")
    hn_1965 = _call("1965-06-15T07:30:00", "Etc/GMT-7")
    assert sg_1965 == bkk_1965
    assert sg_1965 != hn_1965
    utc_1965_z = _call("1965-06-15T01:30:00z", "Asia/Ho_Chi_Minh")
    utc_1965_p7 = _call("1965-06-15T08:30:00+07:00", "Asia/Ho_Chi_Minh")
    local_1965_0830 = _call("1965-06-15T08:30:00", "Asia/Ho_Chi_Minh")
    assert utc_1965_z == utc_1965_p7 == local_1965_0830


def test_post_tam_su_6_the_converts_aware_tz_outside_1943_1975() -> None:
    def _call(bdt: str, tz: str = "Asia/Ho_Chi_Minh") -> dict:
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

    res_z_lower = _call("1990-05-17T01:30:00z")
    res_z_upper = _call("1990-05-17T01:30:00Z")
    res_utc_off = _call("1990-05-17T01:30:00+00:00")
    res_local_0830 = _call("1990-05-17T08:30:00")
    res_local_0130 = _call("1990-05-17T01:30:00")
    assert res_z_lower == res_z_upper == res_utc_off == res_local_0830
    assert res_z_lower != res_local_0130

    # Ngoài Việt Nam: quy đổi theo múi giờ truyền vào (EDT UTC-4 tháng 5/1990)
    res_ny_utc = _call("1990-05-17T01:30:00z", "America/New_York")
    res_ny_local = _call("1990-05-16T21:30:00", "America/New_York")
    assert res_ny_utc == res_ny_local


def test_post_tam_su_6_the_true_solar_time_dien_bien_tphcm_adr0040_and_zero() -> None:
    def _post(body: dict) -> dict:
        resp = _client.post("/api/cross-paradigm/tam-su-6-the", json=body)
        assert resp.status_code == 200, resp.text
        data = resp.json()
        data.pop("elapsed_ms", None)
        return data

    base = {
        "card_id": "mo_rong_lam_an",
        "gender": "nam",
        "as_of_iso": "2027-02-10T09:30:00",
        "reference_year": 2027,
    }

    # 1) Điện Biên 1990-02-15T23:10 -> solar 22:48, đổi Dụng thần/Nhật chủ/verdict, không rò tên tỉnh/kinh độ.
    db_prov = _post({**base, "birth_datetime_local": "1990-02-15T23:10:00", "birth_province": "Điện Biên"})
    db_lon = _post({**base, "birth_datetime_local": "1990-02-15T23:10:00", "birth_longitude": 103.02})
    db_none = _post({**base, "birth_datetime_local": "1990-02-15T23:10:00"})
    assert db_prov == db_lon
    assert db_prov["signals"]["luu_nguyet"]["dung_element"] == "kim"
    assert db_prov["signals"]["luu_nguyet"]["day_element"] == "kim"
    assert db_prov["signals"]["luu_nguyet"]["overall_verdict"] == "thử thách"
    assert db_none["signals"]["luu_nguyet"]["dung_element"] == "thổ"
    assert db_none["signals"]["luu_nguyet"]["day_element"] == "thủy"
    assert db_none["signals"]["luu_nguyet"]["overall_verdict"] == "thuận"
    dump_db = json.dumps(db_prov, ensure_ascii=False).lower()
    assert "điện biên" not in dump_db
    assert "103.02" not in dump_db

    # 2) TP.HCM 1990-05-17T06:55 -> solar 07:06, đổi trụ giờ.
    hcm_prov = _post({**base, "birth_datetime_local": "1990-05-17T06:55:00", "birth_province": "TP.HCM"})
    hcm_none = _post({**base, "birth_datetime_local": "1990-05-17T06:55:00"})
    assert hcm_prov["signals"]["luu_nguyet"]["dung_element"] == "thủy"
    assert hcm_none["signals"]["luu_nguyet"]["dung_element"] == "thổ"

    # 3) ADR-0040 qua API: TP.HCM 1970-06-15T07:30 (Asia/Ho_Chi_Minh) chỉ lùi 1h đúng 1 lần.
    hcm_1970 = _post({
        **base,
        "birth_datetime_local": "1970-06-15T07:30:00",
        "timezone": "Asia/Ho_Chi_Minh",
        "birth_province": "TP.HCM",
    })
    bkk_1970 = _post({
        **base,
        "birth_datetime_local": "1970-06-15T06:30:00",
        "timezone": "Asia/Bangkok",
        "birth_longitude": 106.70,
    })
    hn_1970 = _post({
        **base,
        "birth_datetime_local": "1970-06-15T07:30:00",
        "timezone": "Asia/Ho_Chi_Minh",
        "birth_province": "Hà Nội",
    })
    assert hcm_1970 == bkk_1970
    assert hcm_1970 != hn_1970
    assert hcm_1970["signals"]["luu_nguyet"]["dung_element"] == "hỏa"
    assert hn_1970["signals"]["luu_nguyet"]["dung_element"] == "thủy"

    # 4) Greenwich 0.0° (và int 0) được chấp nhận hợp lệ, KHÔNG bị coi là falsy/None.
    gw_float = _post({**base, "birth_datetime_local": "1990-11-03T12:45:00", "timezone": "UTC", "birth_longitude": 0.0})
    gw_int = _post({**base, "birth_datetime_local": "1990-11-03T12:45:00", "timezone": "UTC", "birth_longitude": 0})
    gw_none = _post({**base, "birth_datetime_local": "1990-11-03T12:45:00", "timezone": "UTC"})
    assert gw_float == gw_int
    assert gw_float != gw_none
    assert gw_float["signals"]["luu_nguyet"]["overall_verdict"] == "thử thách"
    assert gw_none["signals"]["luu_nguyet"]["overall_verdict"] == "trung"


def test_post_tam_su_6_the_rejects_bad_location_422_without_pii_echo() -> None:
    from api.main import app as main_app

    main_client = TestClient(main_app)
    secret_name = "Nguyễn Văn Bí Mật"
    secret_prov = "Tỉnh-Bí-Mật-" + ("A" * 80)
    secret_lon_str = "103.02-bi-mat"

    # Các trường biên trên router độc lập (khớp BuKhuyetTang7Request): 422 tuyệt đối không phản chiếu `input`.
    for raw_lon in ("999.0", "-181.0", "NaN", "Infinity", "-Infinity"):
        resp = _client.post(
            "/api/cross-paradigm/tam-su-6-the",
            content=(
                f'{{"card_id":"doi_viec","full_birth_name":"{secret_name}",'
                f'"birth_datetime_local":"1990-05-17T08:30:00","birth_longitude":{raw_lon}}}'
            ),
            headers={"Content-Type": "application/json"},
        )
        assert resp.status_code == 422, f"Mong 422 cho birth_longitude={raw_lon}, nhận {resp.status_code}"
        assert '"input"' not in resp.text
        assert secret_name not in resp.text
        assert "1990-05-17" not in resp.text

    standalone_bad_cases = [
        {"card_id": "doi_viec", "full_birth_name": secret_name, "birth_datetime_local": "1990-05-17T08:30:00", "birth_longitude": True},
        {"card_id": "doi_viec", "full_birth_name": secret_name, "birth_datetime_local": "1990-05-17T08:30:00", "birth_longitude": "106.7"},
        {"card_id": "doi_viec", "full_birth_name": secret_name, "birth_datetime_local": "1990-05-17T08:30:00", "birth_province": "X" * 81},
        {"card_id": "doi_viec", "full_birth_name": secret_name, "birth_datetime_local": "1990-05-17T08:30:00", "birth_province": 123},
    ]
    for bad in standalone_bad_cases:
        resp = _client.post("/api/cross-paradigm/tam-su-6-the", json=bad)
        assert resp.status_code == 422, f"Mong 422 trên router độc lập cho {bad}, nhận {resp.status_code}"
        body_text = resp.text
        assert '"input"' not in body_text
        assert secret_name not in body_text
        assert "1990-05-17" not in body_text
        assert "106.7" not in body_text
        assert ("X" * 81) not in body_text
        assert "123" not in body_text

    # Toàn bộ trường bị Pydantic chặn (bool, string, province > 80 ký tự) trên app chính có handler lọc `input`.
    for bad in (
        {"card_id": "doi_viec", "full_birth_name": secret_name, "birth_datetime_local": "1990-05-17T08:30:00", "birth_longitude": True},
        {"card_id": "doi_viec", "full_birth_name": secret_name, "birth_datetime_local": "1990-05-17T08:30:00", "birth_longitude": False},
        {"card_id": "doi_viec", "full_birth_name": secret_name, "birth_datetime_local": "1990-05-17T08:30:00", "birth_longitude": secret_lon_str},
        {"card_id": "doi_viec", "full_birth_name": secret_name, "birth_datetime_local": "1990-05-17T08:30:00", "birth_province": secret_prov},
        {"card_id": "doi_viec", "full_birth_name": secret_name, "birth_datetime_local": "1990-05-17T08:30:00", "birth_longitude": 999.0},
        {"card_id": "doi_viec", "full_birth_name": secret_name, "birth_datetime_local": "1990-05-17T08:30:00", "birth_longitude": -181.0},
    ):
        resp = main_client.post("/api/cross-paradigm/tam-su-6-the", json=bad)
        assert resp.status_code == 422, f"Mong 422 cho {bad}, nhận {resp.status_code}"
        assert secret_name not in resp.text
        assert "1990-05-17" not in resp.text
        assert "Tỉnh-Bí-Mật" not in resp.text
        assert secret_lon_str not in resp.text

    for raw_lon in ("NaN", "Infinity", "-Infinity"):
        resp = main_client.post(
            "/api/cross-paradigm/tam-su-6-the",
            content=(
                f'{{"card_id":"doi_viec","full_birth_name":"{secret_name}",'
                f'"birth_datetime_local":"1990-05-17T08:30:00","birth_longitude":{raw_lon}}}'
            ),
            headers={"Content-Type": "application/json"},
        )
        assert resp.status_code == 422
        assert secret_name not in resp.text
        assert "1990-05-17" not in resp.text

