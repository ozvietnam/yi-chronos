"""Khóa mặc định năm âm lịch động (bỏ hardcode 2026) ở /api/tu-vi/dau-quan và trong_cung."""
from __future__ import annotations

from datetime import datetime as _dt

from fastapi.testclient import TestClient

from api.main import app
from engine.tu_vi.from_birth import cast_la_so_from_birth
import engine.tu_vi.from_birth as FB
from engine.tu_vi.phu_the.trong_cung import luat_trong_cung


def _pin_vn_now(monkeypatch, iso_str: str) -> None:
    fixed = _dt.fromisoformat(iso_str)
    monkeypatch.setattr(FB, "_bay_gio_vn", lambda: fixed)


def test_trong_cung_markers_follow_lunar_year(monkeypatch):
    la_so = cast_la_so_from_birth(birth_datetime_local="1990-05-15T10:00", gender="nam")

    # Trước Tết Đinh Mùi (2027-01-01): vẫn là năm âm lịch 2026 -> cửa sổ (2024, 2036).
    _pin_vn_now(monkeypatch, "2027-01-01T10:00")
    r_pre = luat_trong_cung(la_so)
    yrs_pre = [m["year"] for m in r_pre["quy_luat_v2"]["9_luu_nien_markers"]]
    assert yrs_pre and min(yrs_pre) >= 2024 and max(yrs_pre) <= 2036

    # Sau Tết Đinh Mùi (2027-02-07): chuyển sang năm âm lịch 2027 -> cửa sổ (2025, 2037).
    _pin_vn_now(monkeypatch, "2027-02-07T10:00")
    r_post = luat_trong_cung(la_so)
    yrs_post = [m["year"] for m in r_post["quy_luat_v2"]["9_luu_nien_markers"]]
    assert yrs_post and min(yrs_post) >= 2025 and max(yrs_post) <= 2037
    assert yrs_post != yrs_pre


def test_analyze_luu_nien_and_luu_nguyet_default_to_lunar_year(monkeypatch):
    client = TestClient(app)

    _pin_vn_now(monkeypatch, "2027-01-01T10:00")
    r_ln_pre = client.post(
        "/api/tu-vi/analyze/luu_nien",
        json={"birth_datetime_local": "1990-05-15T10:00", "gender": "nam"},
    )
    assert r_ln_pre.status_code == 200
    assert r_ln_pre.json()["years"][0]["year"] == 2026
    assert r_ln_pre.json()["years"][-1]["year"] == 2030

    r_lgn_pre = client.post(
        "/api/tu-vi/analyze/luu_nguyet",
        json={"birth_datetime_local": "1990-05-15T10:00", "gender": "nam"},
    )
    assert r_lgn_pre.status_code == 200
    assert r_lgn_pre.json()["year"] == 2026

    _pin_vn_now(monkeypatch, "2027-02-07T10:00")
    r_ln_post = client.post(
        "/api/tu-vi/analyze/luu_nien",
        json={"birth_datetime_local": "1990-05-15T10:00", "gender": "nam"},
    )
    assert r_ln_post.status_code == 200
    assert r_ln_post.json()["years"][0]["year"] == 2027
    assert r_ln_post.json()["years"][-1]["year"] == 2031

    r_lgn_post = client.post(
        "/api/tu-vi/analyze/luu_nguyet",
        json={"birth_datetime_local": "1990-05-15T10:00", "gender": "nam"},
    )
    assert r_lgn_post.status_code == 200
    assert r_lgn_post.json()["year"] == 2027


def test_dau_quan_endpoint_defaults_to_lunar_year(monkeypatch):
    client = TestClient(app)

    _pin_vn_now(monkeypatch, "2027-01-01T10:00")
    r_pre = client.post(
        "/api/tu-vi/dau-quan",
        json={"birth_datetime_local": "1990-05-15T10:00", "gender": "nam"},
    )
    assert r_pre.status_code == 200
    assert r_pre.json()["year"] == 2026
    assert r_pre.json()["year_branch"] == "Ngọ"

    _pin_vn_now(monkeypatch, "2027-02-07T10:00")
    r_post = client.post(
        "/api/tu-vi/dau-quan",
        json={"birth_datetime_local": "1990-05-15T10:00", "gender": "nam"},
    )
    assert r_post.status_code == 200
    assert r_post.json()["year"] == 2027
    assert r_post.json()["year_branch"] == "Mùi"

    # Tham số tường minh vẫn được tôn trọng.
    r_exp = client.post(
        "/api/tu-vi/dau-quan",
        json={
            "birth_datetime_local": "1990-05-15T10:00",
            "gender": "nam",
            "luu_nguyet_year": 2030,
        },
    )
    assert r_exp.status_code == 200
    assert r_exp.json()["year"] == 2030
