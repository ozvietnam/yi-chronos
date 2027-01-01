"""Hồi quy Đợt 352: chặn boolean, NaN/Inf và kinh độ ngoài [-180, 180] ở `TuViCastRequest`."""
from __future__ import annotations

import pytest
from pydantic import ValidationError

from api.schemas import TuViCastRequest


@pytest.mark.parametrize("bad_lon", [True, False, float("nan"), float("inf"), float("-inf"), -180.1, 180.1, 999.0])
def test_tu_vi_cast_request_rejects_invalid_birth_longitude(bad_lon: object) -> None:
    with pytest.raises(ValidationError):
        TuViCastRequest(
            birth_datetime_local="1990-08-14T10:30",
            gender="nam",
            birth_longitude=bad_lon,  # type: ignore[arg-type]
        )


@pytest.mark.parametrize("good_lon", [None, -180.0, 0.0, 105.85, 106.7, 180.0])
def test_tu_vi_cast_request_accepts_valid_birth_longitude(good_lon: float | None) -> None:
    req = TuViCastRequest(
        birth_datetime_local="1990-08-14T10:30",
        gender="nam",
        birth_longitude=good_lon,
    )
    assert req.birth_longitude == good_lon
