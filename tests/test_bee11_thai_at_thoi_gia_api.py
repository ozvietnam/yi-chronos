# -*- coding: utf-8 -*-
"""Kiểm thử API Bee 11: POST /api/tam-thuc-thiet-ban/thai-at/thoi-gia (72 cục Dương/Âm Độn)."""
from __future__ import annotations

import copy
import re

from fastapi.testclient import TestClient

from api.main import app

_ENDPOINT = "/api/tam-thuc-thiet-ban/thai-at/thoi-gia"
_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_REQUIRED_TOP_KEYS = (
    "status",
    "mode",
    "don_mode",
    "cuc_72",
    "inputs",
    "thai_at",
    "toan_so",
    "source",
    "reading_3_layers",
)
_REQUIRED_LAYERS = ("layer_1_doi_thuong", "layer_2_cau_truc", "layer_3_co_truyen")


def _strip_echoed_inputs(payload: dict) -> dict:
    cleaned = copy.deepcopy(payload)
    if isinstance(cleaned.get("inputs"), dict):
        cleaned["inputs"].pop("datetime_local", None)
        cleaned["inputs"].pop("timezone", None)
    return cleaned


def _assert_valid_reading(data: dict, expected_don: str) -> None:
    for key in _REQUIRED_TOP_KEYS:
        assert key in data, f"Thiếu trường {key!r}"
    assert data["status"] == "ok"
    assert data["mode"] == "thoi_gia"
    assert data["don_mode"] == expected_don
    assert 1 <= data["cuc_72"] <= 72

    r3 = data["reading_3_layers"]
    for layer_key in _REQUIRED_LAYERS:
        assert layer_key in r3 and isinstance(r3[layer_key], dict), f"Thiếu tầng {layer_key!r}"
    assert r3["mode"] == "thoi_gia"

    layer1 = r3["layer_1_doi_thuong"]
    assert layer1
    for field, value in layer1.items():
        assert isinstance(value, str) and value.strip(), f"layer_1_doi_thuong.{field} rỗng"
        assert not _CJK_RE.search(value), f"Lộ chữ Hán tại layer_1_doi_thuong.{field}: {value!r}"


def test_thai_at_thoi_gia_duong_don() -> None:
    client = TestClient(app)
    resp = client.post(
        _ENDPOINT,
        json={"datetime_local": "2027-02-06T09:00", "timezone": "Asia/Ho_Chi_Minh"},
    )
    assert resp.status_code == 200, resp.text
    _assert_valid_reading(resp.json(), "duong")


def test_thai_at_thoi_gia_am_don() -> None:
    client = TestClient(app)
    resp = client.post(
        _ENDPOINT,
        json={"datetime_local": "2027-07-15T09:00", "timezone": "Asia/Ho_Chi_Minh"},
    )
    assert resp.status_code == 200, resp.text
    _assert_valid_reading(resp.json(), "am")


def test_thai_at_thoi_gia_adr0040_etc_gmt_minus_8() -> None:
    client = TestClient(app)
    r_saigon_1970 = client.post(
        _ENDPOINT,
        json={"datetime_local": "1970-06-15T07:15", "timezone": "Etc/GMT-8"},
    )
    r_bangkok_ref = client.post(
        _ENDPOINT,
        json={"datetime_local": "1970-06-15T06:15", "timezone": "Asia/Bangkok"},
    )
    assert r_saigon_1970.status_code == 200, r_saigon_1970.text
    assert r_bangkok_ref.status_code == 200, r_bangkok_ref.text
    j_sg = r_saigon_1970.json()
    j_bk = r_bangkok_ref.json()
    _assert_valid_reading(j_sg, j_bk["don_mode"])
    assert _strip_echoed_inputs(j_sg) == _strip_echoed_inputs(j_bk)


def test_thai_at_thoi_gia_iso_z() -> None:
    client = TestClient(app)
    r_z = client.post(
        _ENDPOINT,
        json={"datetime_local": "2027-02-06T16:30:00Z", "timezone": "Asia/Ho_Chi_Minh"},
    )
    r_local = client.post(
        _ENDPOINT,
        json={"datetime_local": "2027-02-06T23:30:00", "timezone": "Asia/Ho_Chi_Minh"},
    )
    assert r_z.status_code == 200, r_z.text
    assert r_local.status_code == 200, r_local.text
    j_z = r_z.json()
    j_local = r_local.json()
    _assert_valid_reading(j_z, "duong")
    assert _strip_echoed_inputs(j_z) == _strip_echoed_inputs(j_local)


def test_thai_at_thoi_gia_invalid_inputs_return_400_vi() -> None:
    client = TestClient(app)
    cases = [
        {"datetime_local": "2027-02-29T10:00", "timezone": "Asia/Ho_Chi_Minh"},
        {"datetime_local": "", "timezone": "Asia/Ho_Chi_Minh"},
        {"datetime_local": "   ", "timezone": "Asia/Ho_Chi_Minh"},
        {"datetime_local": "2027-02-06T09:00", "timezone": "Mars/Phobos"},
    ]
    for payload in cases:
        resp = client.post(_ENDPOINT, json=payload)
        assert resp.status_code == 400, f"payload={payload!r} -> {resp.status_code} {resp.text}"
        detail = resp.json().get("detail", "")
        assert isinstance(detail, str) and detail.strip()
        assert not _CJK_RE.search(detail)
        # Thông báo tiếng Việt rõ ràng, không lộ traceback/lỗi Python tiếng Anh
        assert any(ch in detail for ch in "ăâđêôơưáàảãạéèẻẽẹíìỉĩịóòỏõọúùủũụýỳỷỹỵ"), detail
