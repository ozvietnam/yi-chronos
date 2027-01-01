"""Đợt 363 — Chặn HTTP 500 khi FastAPI JSON hóa lỗi validation chứa NaN/Infinity/-Infinity."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import _sanitize_validation_json, app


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
    assert isinstance(detail[0]["input"], str)


def test_normal_validation_error_keeps_422_shape() -> None:
    client = TestClient(app, raise_server_exceptions=False)
    resp = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1990-05-15T10:30", "gender": "nam", "birth_longitude": 181.0},
    )
    assert resp.status_code == 422
    assert resp.json()["detail"][0]["loc"][-1] == "birth_longitude"


def test_sanitize_validation_json_handles_nested_non_finite_and_bytes() -> None:
    out = _sanitize_validation_json(
        {"a": float("nan"), "b": [float("inf"), float("-inf"), 1.5], "c": (b"ok",)}
    )
    assert out == {"a": "nan", "b": ["inf", "-inf", 1.5], "c": ["ok"]}
