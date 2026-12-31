"""Hồi quy Ca 304e (P1): GET /api/yi-diep-sequence trả HTTP 422 thay vì 500 với đầu vào biên."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

import api.main as main_mod

client = TestClient(main_mod.app)


@pytest.mark.parametrize("bad_count", [-99999, -1, 0, 7, 11, 50])
def test_yi_diep_sequence_rejects_invalid_diep_count_with_422(bad_count: int) -> None:
    res = client.get("/api/yi-diep-sequence", params={"diep_count": bad_count})
    assert res.status_code == 422, res.text


def test_yi_diep_sequence_rejects_bad_datetime_or_timezone_with_422() -> None:
    assert client.get("/api/yi-diep-sequence", params={"datetime_local": "bad"}).status_code == 422
    assert client.get("/api/yi-diep-sequence", params={"timezone": "Invalid/Zone"}).status_code == 422


def test_yi_diep_sequence_accepts_valid_divisors() -> None:
    for ok_count in (1, 3, 5, 12):
        res = client.get("/api/yi-diep-sequence", params={"diep_count": ok_count})
        assert res.status_code == 200, res.text
        assert res.json()["diep_count"] == ok_count
