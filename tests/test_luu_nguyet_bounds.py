"""Kiểm thử biên tham số GET /api/tu-vi/luu-nguyet & vệ sinh văn bản Gieo Duyên."""
from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app

_ROOT = Path(__file__).resolve().parents[1]
_CLIENT = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize(
    "params",
    [
        {"at": "1990-05-15T10:30:00", "lat": 999},
        {"at": "1990-05-15T10:30:00", "lat": -91},
        {"at": "1990-05-15T10:30:00", "lon": 181},
        {"at": "1990-05-15T10:30:00", "tz_hours": -13},
        {"at": "1990-05-15T10:30:00", "tz_hours": 99},
        {"at": "1990-05-15T10:30:00", "year_start": 1849},
        {"at": "1990-05-15T10:30:00", "year_end": 2150},
    ],
)
def test_tu_vi_luu_nguyet_rejects_out_of_range_params(params: dict) -> None:
    r = _CLIENT.get("/api/tu-vi/luu-nguyet", params=params)
    assert r.status_code == 422, f"{params} -> {r.status_code}: {r.text}"


def test_tu_vi_luu_nguyet_happy_path_200() -> None:
    r = _CLIENT.get("/api/tu-vi/luu-nguyet", params={"at": "1990-05-15T10:30:00"})
    assert r.status_code == 200, r.text


def test_gieo_duyen_and_bac_phai_label_clean() -> None:
    gd = (_ROOT / "client/webapp/src/content/gieo-duyen.md").read_text(encoding="utf-8")
    for bad in ("tuvidauso-zh-q1", "Vương Đình Chi", "Nguyễn Phát Lộc"):
        assert bad not in gd, bad
    vue = (
        _ROOT / "client/webapp/src/components/CungPhuTheBacPhaiPanel.vue"
    ).read_text(encoding="utf-8")
    assert '<div class="school-tag">Trung Châu phái</div>' in vue
