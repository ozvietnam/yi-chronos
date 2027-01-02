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
    assert r_pre.json()["year_note_vi"] == (
        "Hiện là năm âm lịch Bính Ngọ 2026 (trước Tết Đinh Mùi 06/02/2027); "
        "truyền luu_nguyet_year=2027 để xem trước năm Đinh Mùi 2027."
    )

    _pin_vn_now(monkeypatch, "2027-02-07T10:00")
    r_post = client.post(
        "/api/tu-vi/dau-quan",
        json={"birth_datetime_local": "1990-05-15T10:00", "gender": "nam"},
    )
    assert r_post.status_code == 200
    assert r_post.json()["year"] == 2027
    assert r_post.json()["year_branch"] == "Mùi"
    assert r_post.json()["year_note_vi"] == ""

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
    assert r_exp.json()["year_note_vi"] == ""


def test_luu_nien_12_thang_year_note_keeps_year_param(monkeypatch):
    _pin_vn_now(monkeypatch, "2027-01-01T10:00")
    client = TestClient(app)
    r = client.get(
        "/api/tu-vi/luu-nien-12-thang",
        params={"at": "1990-05-15T10:00", "gender": "nam"},
    )
    assert r.status_code == 200
    assert r.json()["year_note_vi"] == (
        "Hiện là năm âm lịch Bính Ngọ 2026 (trước Tết Đinh Mùi 06/02/2027); "
        "truyền year=2027 để xem trước năm Đinh Mùi 2027."
    )


def test_dau_quan_endpoint_clean_labels_tone_and_sources(monkeypatch):
    import json
    import re
    from engine.tu_vi.dau_quan import interpret_dau_quan

    client = TestClient(app)

    forbidden_terms = ("Nô Bộc", "Q3 p0148", "Q3 p0157", "tiểu nhân", "hình khắc", "tử phá gia")
    cases = [
        ("2027-01-01T10:00", {"birth_datetime_local": "1990-05-15T10:30", "gender": "nam"}, 2026, "Ngọ"),
        ("2027-02-07T10:00", {"birth_datetime_local": "1990-05-15T10:30", "gender": "nam"}, 2027, "Mùi"),
        (
            "2027-01-01T10:00",
            {"birth_datetime_local": "1990-05-15T10:30", "gender": "nam", "luu_nguyet_year": 2026},
            2026,
            "Ngọ",
        ),
        (
            "2027-01-01T10:00",
            {"birth_datetime_local": "1990-05-15T10:30", "gender": "nam", "luu_nguyet_year": 2027},
            2027,
            "Mùi",
        ),
        # 2023 (Mão) puts dau_quan_year directly on Cộng sự for 1990-05-15T10:30
        (
            "2027-01-01T10:00",
            {"birth_datetime_local": "1990-05-15T10:30", "gender": "nam", "luu_nguyet_year": 2023},
            2023,
            "Mão",
        ),
    ]
    for pinned_now, payload, exp_year, exp_branch in cases:
        _pin_vn_now(monkeypatch, pinned_now)
        r = client.post("/api/tu-vi/dau-quan", json=payload)
        assert r.status_code == 200, (payload, r.status_code, r.text)
        body = r.json()
        assert body["year"] == exp_year
        assert body["year_branch"] == exp_branch
        blob = json.dumps(body, ensure_ascii=False)
        low = blob.lower()
        for bad in forbidden_terms:
            assert bad.lower() not in low, f"Còn rò {bad!r} ở {payload}: {blob}"
        assert not re.search(r"\bp\d{4}\b", blob), f"Còn mã trang nội bộ ở {payload}"
        assert any(m["palace"] == "Cộng sự" for m in body["dau_quan_months"])
        if exp_year == 2023:
            assert body["dau_quan_year"]["palace"] == "Cộng sự"

    # Kiểm trực tiếp helper: chấp nhận cả khóa nội bộ lẫn tên hiển thị mới.
    for key in ("Nô Bộc", "Cộng sự"):
        for has_cat in (True, False):
            out = interpret_dau_quan(key, has_cat=has_cat)
            assert out["palace"] == "Cộng sự"
            assert "Nô Bộc" not in out["interpretation"]
            assert "tiểu nhân" not in out["interpretation"].lower()
            assert not re.search(r"\bp\d{4}\b", out["source"])
    for has_cat in (True, False):
        out_tt = interpret_dau_quan("Tử Tức", has_cat=has_cat)
        assert "hình khắc" not in out_tt["interpretation"].lower()
        assert "tử phá gia" not in out_tt["interpretation"].lower()
        assert not re.search(r"\bp\d{4}\b", out_tt["interpretation"] + out_tt["source"])
