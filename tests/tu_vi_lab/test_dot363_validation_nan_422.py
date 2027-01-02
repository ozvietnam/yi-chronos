"""Đợt 363 (cập nhật Bee 31) — Chặn HTTP 500 khi FastAPI JSON hóa lỗi validation chứa NaN/Infinity/-Infinity/bytes/lồng sâu
và chặn phản chiếu khóa 'input' (Zero-PII 422 toàn kho).
"""
from __future__ import annotations

import asyncio
import json

import pytest
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient

from api.main import _safe_request_validation_handler, app


@pytest.mark.parametrize("bad_token", ["NaN", "Infinity", "-Infinity"])
def test_holistic_verify_returns_422_on_non_finite_json(bad_token: str) -> None:
    client = TestClient(app, raise_server_exceptions=False)
    resp = client.post(
        "/api/tu-vi/holistic-verify",
        content=f'{{"birth_datetime_local":"1990-05-15T10:30","gender":"nam","birth_longitude":{bad_token}}}',
        headers={"Content-Type": "application/json"},
    )
    assert resp.status_code == 422
    detail = resp.json()["detail"]
    assert isinstance(detail, list) and detail
    assert detail[0]["type"] == "finite_number"
    assert detail[0]["loc"][-1] == "birth_longitude"
    assert detail[0]["msg"]
    assert "input" not in detail[0]
    assert bad_token not in resp.text


def test_normal_validation_error_keeps_422_shape() -> None:
    client = TestClient(app, raise_server_exceptions=False)
    resp = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1990-05-15T10:30", "gender": "nam", "birth_longitude": 181.0},
    )
    assert resp.status_code == 422
    err = resp.json()["detail"][0]
    assert err["loc"][-1] == "birth_longitude"
    assert err["type"] == "less_than_equal"
    assert err["ctx"] == {"le": 180.0}
    assert "input" not in err
    assert "181.0" not in resp.text


def test_handler_handles_non_utf8_bytes_bytearray_nan_key_and_deep_nesting() -> None:
    exc = RequestValidationError(
        errors=[
            {
                "type": "value_error",
                "loc": ("body", "x"),
                "msg": "bad",
                "input": {
                    "secret": "CANARY_DOT363_RAW_INPUT",
                    "b": b"\xff\xfe",
                    "ba": bytearray(b"\xff\xfe"),
                    "d": (float("inf"), float("-inf")),
                    float("nan"): 1.5,
                },
                "ctx": {
                    "b": b"\xff\xfe",
                    "ba": bytearray(b"\xff\xfe"),
                    "d": (float("inf"), float("-inf")),
                    float("nan"): 1.5,
                },
            }
        ]
    )
    resp = asyncio.run(_safe_request_validation_handler(None, exc))  # type: ignore[arg-type]
    assert resp.status_code == 422
    body_text = resp.body.decode("utf-8")
    assert "CANARY_DOT363_RAW_INPUT" not in body_text
    parsed = json.loads(body_text)
    assert "input" not in parsed["detail"][0]
    ctx = parsed["detail"][0]["ctx"]
    assert ctx["b"] == "\ufffd\ufffd"
    assert ctx["ba"] == "\ufffd\ufffd"
    assert ctx["d"] == ["inf", "-inf"]
    assert ctx["nan"] == 1.5

    # Lồng sâu > 64 cấp không nổ RecursionError (cả trong input bị loại bỏ lẫn trong ctx được cắt sâu)
    nested: object = "leaf"
    for _ in range(1100):
        nested = {"a": nested}
    exc_deep = RequestValidationError(
        errors=[{"type": "value_error", "loc": ("body",), "msg": "deep", "input": nested, "ctx": {"deep": nested}}]
    )
    resp_deep = asyncio.run(_safe_request_validation_handler(None, exc_deep))  # type: ignore[arg-type]
    assert resp_deep.status_code == 422
    deep_text = resp_deep.body.decode("utf-8")
    parsed_deep = json.loads(deep_text)
    assert "input" not in parsed_deep["detail"][0]
    assert '"<nested>"' in deep_text
