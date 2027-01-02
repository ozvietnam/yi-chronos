# -*- coding: utf-8 -*-
"""Kiểm thử API Bee 38 (`decisions/0063` Tầng 7) — POST /api/cross-paradigm/bu-khuyet-tang-7.

Khớp hợp đồng `BuKhuyetTang7Card.vue` (`#2231`) và `build_tang_7_companions_summary` (`#2230`):
0-LLM, Zero-PII (response + log + 422), công khai có giới hạn tốc độ, ADR-0040, warm_p95 < 20ms.
"""
from __future__ import annotations

import json
import logging
import re
import time
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

import api.cross_paradigm as mod
from api.cross_paradigm import router
from engine.cross_paradigm.bu_khuyet_tang_7 import _clear_caches

_app = FastAPI()
_app.include_router(router)
_client = TestClient(_app)

_ENDPOINT = "/api/cross-paradigm/bu-khuyet-tang-7"
_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_RAW_TOKENS = ("PUBLIC_DOMAIN", "urn:yi:", "SP_", "exc_info=True")


def _strip_timing(payload: dict) -> dict:
    clean = json.loads(json.dumps(payload, ensure_ascii=False))
    clean.pop("elapsed_ms", None)
    if isinstance(clean.get("self_year_cross"), dict):
        clean["self_year_cross"].pop("elapsed_ms", None)
    for item in clean.get("items") or []:
        if isinstance(item, dict):
            item.pop("elapsed_ms", None)
    return clean


def _assert_clean_and_no_pii(payload: dict, secrets: tuple[str, ...]) -> None:
    dump = json.dumps(payload, ensure_ascii=False)
    low = dump.lower()
    for secret in secrets:
        assert secret.lower() not in low, f"Phát hiện rò PII trong phản hồi: {secret!r}"
    assert not _CJK_RE.search(dump), "Phát hiện ký tự CJK trong phản hồi"
    for tok in _RAW_TOKENS:
        assert tok not in dump, f"Phát hiện mã thô {tok!r} trong phản hồi"


def test_post_bu_khuyet_tang_7_public_zero_companions_and_minimal() -> None:
    resp = _client.post(_ENDPOINT, json={})
    assert resp.status_code == 200
    data = resp.json()
    assert data["zero_llm"] is True
    assert data["method_id"] == "bu_khuyet_tang_7_v1"
    assert data["companion_count"] == 0
    assert data["items"] == []
    assert data["by_relation"] == {"spouse": 0, "child": 0, "partner": 0}
    assert isinstance(data["self_year_cross"], dict)
    assert data["solar_term_boundary_note"]
    assert data["overall_note"]
    assert len(data["sources"]) >= 4
    for src in data["sources"]:
        assert src.get("book_id") and src.get("title_vi")
    _assert_clean_and_no_pii(data, ())


def test_post_bu_khuyet_tang_7_ui_contract_zero_and_two_companions() -> None:
    # Khớp sát payload của BuKhuyetTang7Card.vue / BuKhuyetTang7Card.test.js
    payload_0 = {
        "self_profile": {"birth_datetime_local": "1988-03-12T06:15:00", "gender": "nam"},
        "companions": [],
        "reference_year": 2027,
        "timezone": "Asia/Ho_Chi_Minh",
        "as_of_iso": "2027-02-10T09:30:00",
    }
    r0 = _client.post(_ENDPOINT, json=payload_0)
    assert r0.status_code == 200
    d0 = r0.json()
    assert d0["zero_llm"] is True
    assert d0["reference_year"] == 2027
    assert d0["reference_year_can_chi"] == "Đinh Mùi"
    assert d0["companion_count"] == 0
    assert d0["self_year_cross"]["before_lap_xuan"] is False
    _assert_clean_and_no_pii(d0, ("1988-03-12", "1988", "06:15"))

    # 2 người đồng hành (spouse + partner) + 3 người (thêm child)
    payload_2 = {
        "self_profile": {
            "birth_datetime_local": "1988-03-12T06:15:00",
            "gender": "nam",
            "full_birth_name": "Trần Văn Khoa",
            "current_name": "Khoa Trần",
        },
        "companions": [
            {
                "relation": "spouse",
                "birth_datetime_local": "1992-07-24T14:30:00",
                "gender": "nữ",
                "full_birth_name": "Nguyễn Thị Lan Anh",
                "current_name": "Lan Anh",
            },
            {
                "relation": "partner",
                "birth_datetime_local": "1996-01-19T09:10:00",
                "gender": "nam",
                "full_birth_name": "Phạm Đức Huy",
                "current_name": "Huy Phạm",
            },
        ],
        "reference_year": 2027,
        "timezone": "Asia/Ho_Chi_Minh",
        "as_of_iso": "2027-02-10T09:30:00",
    }
    r2 = _client.post(_ENDPOINT, json=payload_2)
    assert r2.status_code == 200
    d2 = r2.json()
    assert d2["zero_llm"] is True
    assert d2["companion_count"] == 2
    assert d2["by_relation"] == {"spouse": 1, "child": 0, "partner": 1}
    assert len(d2["items"]) == 2
    assert [it["relation"] for it in d2["items"]] == ["spouse", "partner"]

    secrets = (
        "trần văn khoa", "tran van khoa", "khoa trần", "1988-03-12", "1988", "06:15",
        "nguyễn thị lan anh", "nguyen thi lan anh", "lan anh", "1992-07-24", "1992", "14:30",
        "phạm đức huy", "pham duc huy", "huy phạm", "1996-01-19", "1996", "09:10",
    )
    _assert_clean_and_no_pii(d2, secrets)

    for it in d2["items"]:
        assert it["relation_label_vi"]
        assert it["slot_label"]
        assert isinstance(it["ba_dong_bu_tru"], list) and len(it["ba_dong_bu_tru"]) == 3
        assert all(isinstance(line, str) and line.strip() for line in it["ba_dong_bu_tru"])
        assert isinstance(it["harmony_score"], dict)
        assert "harmony_label" in it["harmony_score"]
        assert "listen_points_count" in it["harmony_score"]
        assert isinstance(it["ngu_hanh_complement"], dict)
        assert isinstance(it["than_so_complement"], dict)
        assert isinstance(it["year_cross"], dict)
        assert it["zero_llm"] is True


def test_post_bu_khuyet_tang_7_all_three_roles_and_aliases() -> None:
    payload = {
        "self_profile": {
            "birth_date": "1985-11-03",
            "gender": "nữ",
            "name": "Lê Minh Châu",
        },
        "companions": [
            {"relation": "spouse", "birth_datetime_local": "1984-02-15T07:30:00", "gender": "nam"},
            {"role": "child", "birth_date": "2012-06-20", "gender": "nữ"},
            {"role": "cong_su", "birth_datetime_local": "1990-12-28T11:05:00", "gender": "nam"},
        ],
        "reference_year": 2028,
        "as_of_iso": "2028-06-15",
    }
    resp = _client.post(_ENDPOINT, json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["reference_year"] == 2028
    assert data["reference_year_can_chi"] == "Mậu Thân"
    assert data["by_relation"] == {"spouse": 1, "child": 1, "partner": 1}
    assert [it["relation"] for it in data["items"]] == ["spouse", "child", "partner"]
    assert [it["relation_label_vi"] for it in data["items"]] == [
        "Bạn đời / Người thương",
        "Con cái",
        "Cộng sự",
    ]
    _assert_clean_and_no_pii(
        data,
        ("lê minh châu", "1985-11-03", "1985", "1984-02-15", "1984", "2012-06-20", "2012", "1990-12-28", "1990", "2027"),
    )


def test_post_bu_khuyet_tang_7_adr0040_and_aware_tz_conversion() -> None:
    def _call(self_bdt: str, self_tz: str, comp_bdt: str = "1992-07-24T14:30:00", comp_tz: str = "Asia/Ho_Chi_Minh") -> dict:
        resp = _client.post(
            _ENDPOINT,
            json={
                "self_profile": {"birth_datetime_local": self_bdt, "gender": "nam", "timezone": self_tz},
                "companions": [{"relation": "spouse", "birth_datetime_local": comp_bdt, "gender": "nữ", "timezone": comp_tz}],
                "reference_year": 2027,
                "as_of_iso": "2027-02-10T09:30:00",
                "timezone": self_tz,
            },
        )
        assert resp.status_code == 200, resp.text
        return _strip_timing(resp.json())

    # Năm 1970: Sài Gòn (Etc/GMT-8) 07:30 == Bangkok 06:30 != Hà Nội (Etc/GMT-7) 07:30
    saigon = _call("1970-06-15T07:30:00", "Etc/GMT-8")
    bangkok = _call("1970-06-15T06:30:00", "Asia/Bangkok")
    hanoi = _call("1970-06-15T07:30:00", "Etc/GMT-7")
    assert saigon == bangkok
    assert saigon != hanoi

    # Áp dụng ADR-0040 cho cả companion độc lập với self_profile
    c_saigon = _call("1990-05-17T08:30:00", "Asia/Ho_Chi_Minh", "1970-06-15T07:30:00", "Etc/GMT-8")
    c_bangkok = _call("1990-05-17T08:30:00", "Asia/Ho_Chi_Minh", "1970-06-15T06:30:00", "Asia/Bangkok")
    c_hanoi = _call("1990-05-17T08:30:00", "Asia/Ho_Chi_Minh", "1970-06-15T07:30:00", "Etc/GMT-7")
    assert c_saigon == c_bangkok
    assert c_saigon != c_hanoi

    # Năm 1965: aware UTC không bị ZoneInfo('Asia/Ho_Chi_Minh') lịch sử hoàn tác
    utc_1965_z = _call("1965-06-15T01:30:00z", "Asia/Ho_Chi_Minh")
    utc_1965_p7 = _call("1965-06-15T08:30:00+07:00", "Asia/Ho_Chi_Minh")
    local_1965_0830 = _call("1965-06-15T08:30:00", "Asia/Ho_Chi_Minh")
    assert utc_1965_z == utc_1965_p7 == local_1965_0830

    # Ngoài 1943–1975: quy đổi đúng tzinfo về múi giờ người dùng (VN & NY)
    res_z_lower = _call("1990-05-17T01:30:00z", "Asia/Ho_Chi_Minh")
    res_z_upper = _call("1990-05-17T01:30:00Z", "Asia/Ho_Chi_Minh")
    res_utc_off = _call("1990-05-17T01:30:00+00:00", "Asia/Ho_Chi_Minh")
    res_local_0830 = _call("1990-05-17T08:30:00", "Asia/Ho_Chi_Minh")
    res_local_0130 = _call("1990-05-17T01:30:00", "Asia/Ho_Chi_Minh")
    assert res_z_lower == res_z_upper == res_utc_off == res_local_0830
    assert res_z_lower != res_local_0130

    res_ny_utc = _call("1990-05-17T01:30:00z", "America/New_York")
    res_ny_local = _call("1990-05-16T21:30:00", "America/New_York")
    assert res_ny_utc == res_ny_local

    # 1945 (giờ Nhật sớm 2h): idempotent không lùi đúp
    r_1945_naive = _call("1945-05-15T10:30:00", "Asia/Ho_Chi_Minh")
    r_1945_shifted = _call("1945-05-15T08:30:00+07:00", "Asia/Ho_Chi_Minh")
    assert r_1945_naive == r_1945_shifted


def test_post_bu_khuyet_tang_7_rejects_gt_12_and_invalid_without_pii_echo() -> None:
    secret_name = "Nguyễn Mật Tuyệt Mật"
    secret_bad_bdt = "1992/99/99-bi-mat"
    too_many = [
        {
            "relation": "partner",
            "birth_datetime_local": "1992-07-24T14:30:00",
            "gender": "nữ",
            "full_birth_name": f"{secret_name} {i}",
        }
        for i in range(13)
    ]
    bad_cases = [
        {"self_profile": {"full_birth_name": secret_name}, "companions": too_many},
        {"self_profile": secret_name},
        {"companions": [secret_name]},
        {"companions": secret_name},
        {"self_profile": {"birth_datetime_local": secret_bad_bdt, "full_birth_name": secret_name}},
        {"self_profile": {"birth_datetime_local": "1850-01-01T08:00:00", "full_birth_name": secret_name}},
        {"self_profile": {"birth_datetime_local": "2150-01-01T08:00:00", "full_birth_name": secret_name}},
        {"companions": [{"birth_datetime_local": secret_bad_bdt, "full_birth_name": secret_name}]},
        {"self_profile": {"gender": "bi_mat", "full_birth_name": secret_name}},
        {"self_profile": {"birth_mien": "trung_bi_mat", "full_birth_name": secret_name}},
        {"self_profile": {"birth_longitude": 999.0}},
        {"self_profile": {"birth_longitude": True}},
        {"self_profile": {"name_order": "bi_mat"}},
        {"self_profile": {"full_birth_name": "A" * 121}},
        {"companions": [{"relation": "ke_thu_bi_mat", "full_birth_name": secret_name}]},
        {"timezone": "Mars/Phobos"},
        {"as_of_iso": secret_bad_bdt},
        {"reference_year": 1800},
        {"reference_year": 2200},
        {"reference_year": True},
        {"reference_year": 2027.5},
        {"reference_year": "2027"},
    ]
    for bad in bad_cases:
        resp = _client.post(_ENDPOINT, json=bad)
        assert resp.status_code == 422, f"Mong 422 cho {bad!r}, nhận {resp.status_code}: {resp.text}"
        text = resp.text
        for secret in (secret_name, secret_bad_bdt, "1850-01-01", "2150-01-01", "ke_thu_bi_mat", "trung_bi_mat", "bi_mat", "Mars/Phobos", "1800", "2200"):
            assert secret not in text, f"422 phản chiếu dữ liệu nhạy cảm {secret!r}: {text}"


def test_post_bu_khuyet_tang_7_rate_limit_429() -> None:
    with patch("engine.ratelimit.allow", return_value=False):
        resp = _client.post(_ENDPOINT, json={"self_profile": {}, "companions": []})
    assert resp.status_code == 429


def test_post_bu_khuyet_tang_7_no_pii_logs_and_no_exc_info() -> None:
    logged_messages: list[str] = []

    class _CaptureHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            logged_messages.append(record.getMessage())

    handler = _CaptureHandler()
    root_logger = logging.getLogger()
    root_logger.addHandler(handler)
    try:
        resp = _client.post(
            _ENDPOINT,
            json={
                "self_profile": {
                    "birth_datetime_local": "1994-11-23T20:15:00",
                    "gender": "nữ",
                    "full_birth_name": "Trần Minh Thư",
                    "current_name": "Minh Thư",
                },
                "companions": [
                    {
                        "relation": "partner",
                        "birth_datetime_local": "1991-04-08T10:00:00",
                        "gender": "nam",
                        "full_birth_name": "Đỗ Hoàng Long",
                    }
                ],
                "reference_year": 2027,
            },
        )
        assert resp.status_code == 200
    finally:
        root_logger.removeHandler(handler)

    joined_logs = "\n".join(logged_messages).lower()
    for secret in ("trần minh thư", "minh thư", "đỗ hoàng long", "1994-11-23", "1991-04-08", "20:15"):
        assert secret not in joined_logs
    src = open(mod.__file__, encoding="utf-8").read()
    assert "exc_info=True" not in src


def test_post_bu_khuyet_tang_7_warm_p95_under_20ms() -> None:
    _clear_caches()
    payload = {
        "self_profile": {
            "birth_datetime_local": "1988-03-12T06:15:00",
            "gender": "nam",
            "full_birth_name": "Trần Văn Khoa",
            "current_name": "Khoa Trần",
        },
        "companions": [
            {
                "relation": "spouse",
                "birth_datetime_local": "1992-07-24T14:30:00",
                "gender": "nữ",
                "full_birth_name": "Nguyễn Thị Lan Anh",
            },
            {
                "relation": "partner",
                "birth_datetime_local": "1996-01-19T09:10:00",
                "gender": "nam",
                "full_birth_name": "Phạm Đức Huy",
            },
        ],
        "reference_year": 2027,
        "timezone": "Asia/Ho_Chi_Minh",
        "as_of_iso": "2027-02-10T09:30:00",
    }
    # Làm ấm cache tất định 0 PII
    warm_resp = _client.post(_ENDPOINT, json=payload)
    assert warm_resp.status_code == 200

    timings_ms: list[float] = []
    engine_ms: list[float] = []
    for _ in range(25):
        t0 = time.perf_counter()
        r = _client.post(_ENDPOINT, json=payload)
        dt_ms = (time.perf_counter() - t0) * 1000.0
        assert r.status_code == 200
        timings_ms.append(dt_ms)
        engine_ms.append(float(r.json()["elapsed_ms"]))

    timings_ms.sort()
    engine_ms.sort()
    idx_p95 = min(len(timings_ms) - 1, int(0.95 * len(timings_ms)))
    assert engine_ms[idx_p95] < 20.0, f"engine warm_p95={engine_ms[idx_p95]:.2f}ms >= 20ms"
    assert timings_ms[idx_p95] < 20.0, f"http warm_p95={timings_ms[idx_p95]:.2f}ms >= 20ms"
