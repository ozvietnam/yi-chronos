"""Đợt 363 — Chặn HTTP 500 khi FastAPI JSON hóa lỗi validation chứa NaN/Infinity/-Infinity/bytes/lồng sâu."""
from __future__ import annotations

import asyncio
import json

import pytest
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient

from api.main import _safe_request_validation_handler, app


@pytest.mark.parametrize(
    "bad_token,expected_str",
    [("NaN", "nan"), ("Infinity", "inf"), ("-Infinity", "-inf")],
)
def test_holistic_verify_returns_422_on_non_finite_json(bad_token: str, expected_str: str) -> None:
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
    assert detail[0]["input"] == expected_str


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
    assert err["input"] == 181.0


def test_handler_handles_non_utf8_bytes_bytearray_nan_key_and_deep_nesting() -> None:
    exc = RequestValidationError(
        errors=[
            {
                "type": "value_error",
                "loc": ("body", "x"),
                "msg": "bad",
                "input": {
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
    parsed = json.loads(resp.body)
    inp = parsed["detail"][0]["input"]
    assert inp["b"] == "\ufffd\ufffd"
    assert inp["ba"] == "\ufffd\ufffd"
    assert inp["d"] == ["inf", "-inf"]
    assert inp["nan"] == 1.5

    # Lồng sâu > 64 cấp không nổ RecursionError
    nested: object = "leaf"
    for _ in range(1100):
        nested = {"a": nested}
    exc_deep = RequestValidationError(errors=[{"type": "value_error", "loc": ("body",), "msg": "deep", "input": nested}])
    resp_deep = asyncio.run(_safe_request_validation_handler(None, exc_deep))  # type: ignore[arg-type]
    assert resp_deep.status_code == 422
    assert '"<nested>"' in resp_deep.body.decode("utf-8")
