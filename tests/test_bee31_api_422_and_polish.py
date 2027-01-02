# -*- coding: utf-8 -*-
"""Hồi quy Bee 31: chặn phản chiếu khóa 'input' trong HTTP 422 toàn kho, sửa chính tả 'Oi nóng' Thái Ất,
và kiểm sạch 'máy xét' / CJK ở luan_giai của POST /api/bat-tu/luan-giai.
"""
from __future__ import annotations

import asyncio
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

import pytest
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient

from api.main import _safe_request_validation_handler, app
from engine.tam_thuc.thai_at import _SOLAR_TERM_PLAIN

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_MAY_XET_RE = re.compile(r"máy\s*xét", re.IGNORECASE)


def _assert_no_input_key(obj: Any, path: str = "$") -> None:
    if isinstance(obj, dict):
        assert "input" not in obj, f"Còn khóa 'input' tại {path}: {obj!r}"
        for k, v in obj.items():
            _assert_no_input_key(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _assert_no_input_key(v, f"{path}[{i}]")


def test_422_strips_input_and_never_echoes_sensitive_values() -> None:
    client = TestClient(app, raise_server_exceptions=False)

    # 1. Mật khẩu gửi kèm payload thiếu trường bắt buộc (missing).
    canary_pw = "CANARY_SECRET_PASS_9981"
    r_login = client.post("/api/auth/login", json={"password": canary_pw})
    assert r_login.status_code == 422
    assert canary_pw not in r_login.text
    d_login = r_login.json()["detail"]
    _assert_no_input_key(d_login)
    assert d_login[0]["type"] == "missing"
    assert d_login[0]["loc"] == ["body", "email"]
    assert d_login[0]["msg"]

    # 2. Tên giả quá dài + ngày sinh sai kiểu list.
    canary_name = "CANARY_FULL_NAME_" + ("Z" * 150)
    canary_date = "CANARY_BIRTH_LIST_1990"
    r_ts = client.post(
        "/api/than-so/cast",
        json={"full_birth_name": canary_name, "birth_date": [canary_date]},
    )
    assert r_ts.status_code == 422
    assert canary_name not in r_ts.text
    assert canary_date not in r_ts.text
    _assert_no_input_key(r_ts.json()["detail"])

    # 3. Kiểu list cho trường chuỗi birth_datetime_local.
    canary_dt = "CANARY_DT_LIST_1990_05_15"
    r_dt = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": [canary_dt], "gender": "nam"},
    )
    assert r_dt.status_code == 422
    assert canary_dt not in r_dt.text
    d_dt = r_dt.json()["detail"]
    _assert_no_input_key(d_dt)
    assert d_dt[0]["type"] == "string_type"
    assert d_dt[0]["loc"] == ["body", "birth_datetime_local"]


@pytest.mark.parametrize("bad_token", ["NaN", "Infinity", "-Infinity"])
def test_422_non_finite_and_bounds_preserve_metadata_without_input(bad_token: str) -> None:
    client = TestClient(app, raise_server_exceptions=False)
    r_nf = client.post(
        "/api/tu-vi/holistic-verify",
        content=f'{{"birth_datetime_local":"1990-05-15T10:30","gender":"nam","birth_longitude":{bad_token}}}',
        headers={"Content-Type": "application/json"},
    )
    assert r_nf.status_code == 422
    d_nf = r_nf.json()["detail"]
    _assert_no_input_key(d_nf)
    assert d_nf[0]["type"] == "finite_number"
    assert d_nf[0]["loc"][-1] == "birth_longitude"
    assert d_nf[0]["msg"]

    r_le = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1990-05-15T10:30", "gender": "nam", "birth_longitude": 181.0},
    )
    assert r_le.status_code == 422
    assert "181.0" not in r_le.text
    d_le = r_le.json()["detail"]
    _assert_no_input_key(d_le)
    assert d_le[0]["type"] == "less_than_equal"
    assert d_le[0]["loc"][-1] == "birth_longitude"
    assert d_le[0]["ctx"] == {"le": 180.0}


def test_validation_handler_strips_nested_input_and_sanitizes_ctx() -> None:
    nested_deep: object = "leaf"
    for _ in range(1100):
        nested_deep = {"a": nested_deep}

    exc = RequestValidationError(
        errors=[
            {
                "type": "value_error",
                "loc": ("body", "x"),
                "msg": "bad",
                "input": {"secret": "CANARY_TOP_INPUT"},
                b"input": "CANARY_BYTES_KEY_INPUT",
                "ctx": {
                    "input": "CANARY_NESTED_CTX_INPUT",
                    "items": [{"input": "CANARY_LIST_INPUT", "ok": 1}],
                    "b": b"\xff\xfe",
                    "ba": bytearray(b"\xff\xfe"),
                    "d": (float("inf"), float("-inf")),
                    float("nan"): 1.5,
                    "deep": nested_deep,
                },
            }
        ]
    )
    resp = asyncio.run(_safe_request_validation_handler(None, exc))  # type: ignore[arg-type]
    assert resp.status_code == 422
    body_text = resp.body.decode("utf-8")
    for canary in (
        "CANARY_TOP_INPUT",
        "CANARY_BYTES_KEY_INPUT",
        "CANARY_NESTED_CTX_INPUT",
        "CANARY_LIST_INPUT",
    ):
        assert canary not in body_text
    parsed = json.loads(body_text)
    _assert_no_input_key(parsed)
    ctx = parsed["detail"][0]["ctx"]
    assert ctx["items"] == [{"ok": 1}]
    assert ctx["b"] == "\ufffd\ufffd"
    assert ctx["ba"] == "\ufffd\ufffd"
    assert ctx["d"] == ["inf", "-inf"]
    assert ctx["nan"] == 1.5
    assert '"<nested>"' in body_text


def test_thai_at_tieu_thu_spelling_fixed() -> None:
    assert "Oi nóng" in _SOLAR_TERM_PLAIN["Tiểu thử"]
    assert "Oai nóng" not in _SOLAR_TERM_PLAIN["Tiểu thử"]
    src = Path(__file__).resolve().parent.parent / "engine" / "tam_thuc" / "thai_at.py"
    text = src.read_text(encoding="utf-8")
    assert text.count("Oi nóng") >= 1
    assert text.count("Oai nóng") == 0


def test_bat_tu_luan_giai_zero_may_xet_and_zero_cjk_in_luan_giai() -> None:
    client = TestClient(app, raise_server_exceptions=False)
    r = client.post(
        "/api/bat-tu/luan-giai",
        json={"birth_datetime_local": "1990-03-15T08:20", "gender": "nữ"},
    )
    assert r.status_code == 200
    full_nfc = unicodedata.normalize("NFC", r.text)
    assert len(_MAY_XET_RE.findall(full_nfc)) == 0
    luan_giai_json = json.dumps(r.json()["luan_giai"], ensure_ascii=False)
    assert len(_CJK_RE.findall(luan_giai_json)) == 0
