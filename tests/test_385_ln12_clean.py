# -*- coding: utf-8 -*-
"""Hồi quy Ca 386 cho GET /api/tu-vi/luu-nien-12-thang ([385-LN12-PD-01], [385-LN12-2026-01])."""
from __future__ import annotations

import json
from datetime import datetime

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from api import tu_vi_routes
from engine.tu_vi import from_birth
from engine.tu_vi.tu_hoa_phai import PHAI

_BANNED_TERMS = (
    "Lục Bân Triệu",
    "Vương Đình Chi",
    "Vân Đằng Thái Thứ Lang",
    "Tử Vi Đẩu Số Tân Biên",
    "Tân Biên",
    "Trung Châu Tử Vi Đẩu Số",
    "Trung Châu",
    "Tứ hóa thực chiến sơ cấp",
    "Tử vi nghiệm lý",
    "Đằng Sơn",
)


def _client() -> TestClient:
    app = FastAPI()
    app.include_router(tu_vi_routes.router)
    return TestClient(app)


def _walk_strings(obj, path: str = "$"):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            yield from _walk_strings(item, f"{path}[{i}]")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk_strings(v, f"{path}.{k}")


def _assert_clean_public_payload(data: dict) -> None:
    raw_json = json.dumps(data, ensure_ascii=False)
    for term in _BANNED_TERMS:
        assert term not in raw_json, f"Rò tên sách/tác giả bản quyền: {term!r}"

    for path, val in _walk_strings(data):
        assert "Nô Bộc" not in val, f"Rò 'Nô Bộc' tại {path}: {val!r}"
        assert "*" not in val, f"Rò Markdown thô '*' tại {path}: {val!r}"

    assert data["epistemic_note_vi"].find("(Tử Vi Đẩu Số)") != -1
    assert "(*Tử Vi Đẩu Số*)" not in data["epistemic_note_vi"]

    assert isinstance(data["citations"], list) and len(data["citations"]) >= 4
    by_id = {c["id"]: c for c in data["citations"]}
    assert by_id["toan-thu"]["license_spdx"] == "PUBLIC-DOMAIN"
    assert by_id["tan-bien"]["license_spdx"] == "REFERENCE_CITATION"
    assert by_id["trung-chau"]["license_spdx"] == "REFERENCE_CITATION"
    assert by_id["dang-son"]["license_spdx"] == "REFERENCE_CITATION"
    for c in data["citations"]:
        assert set(c.keys()) == {"id", "title_vi", "role_vi", "license_spdx"}


def test_default_before_tet_2027_clean_and_year_note(monkeypatch):
    monkeypatch.setattr(from_birth, "_bay_gio_vn", lambda: datetime(2027, 1, 2, 10, 0))
    client = _client()

    r = client.get(
        "/api/tu-vi/luu-nien-12-thang",
        params={"at": "1990-05-15T10:30", "gender": "nam"},
    )
    assert r.status_code == 200, r.text
    d = r.json()

    _assert_clean_public_payload(d)
    assert d["nam_am_lich"] == 2026
    assert d["can_chi_nam"] == "Bính Ngọ"
    assert d["tet_solar_date"] == "2026-02-17"
    assert d["tu_hoa_phai"]["nguon"] == "Hệ quy chiếu Tứ Hóa cổ truyền (bản đối chiếu 1)"
    assert d["year_note_vi"] == (
        "Hiện là năm âm lịch Bính Ngọ 2026 (trước Tết Đinh Mùi 06/02/2027); "
        "truyền year=2027 để xem trước năm Đinh Mùi 2027."
    )
    # Bảo đảm đổi nhãn Cộng Sự đồng bộ trên palace và signature_tokens
    assert "Cộng Sự" in json.dumps(d["van_12_thang"], ensure_ascii=False)
    assert any("Cộng Sự" in tok for tok in d["signature_tokens"])


def test_explicit_year_2027_clean_and_empty_year_note(monkeypatch):
    monkeypatch.setattr(from_birth, "_bay_gio_vn", lambda: datetime(2027, 1, 2, 10, 0))
    client = _client()

    r = client.get(
        "/api/tu-vi/luu-nien-12-thang",
        params={"at": "1990-05-15T10:30", "gender": "nam", "year": 2027},
    )
    assert r.status_code == 200, r.text
    d = r.json()

    _assert_clean_public_payload(d)
    assert d["nam_am_lich"] == 2027
    assert d["can_chi_nam"] == "Đinh Mùi"
    assert d["tet_solar_date"] == "2027-02-06"
    assert d["year_note_vi"] == ""


@pytest.mark.parametrize("phai_id", sorted(PHAI.keys()))
def test_all_tu_hoa_phai_public_clean(phai_id: str):
    client = _client()
    r = client.get(
        "/api/tu-vi/luu-nien-12-thang",
        params={"at": "1990-05-15T10:30", "gender": "nam", "year": 2025, "tu_hoa_phai": phai_id},
    )
    assert r.status_code == 200, r.text
    d = r.json()

    _assert_clean_public_payload(d)
    assert d["co_thang_nhuan"] is True
    assert d["phuong_an_nhuan"] is not None
    assert "Đằng Sơn" not in d["phuong_an_nhuan"]["nguon_vi"]
    if phai_id == "thien_luong":
        assert "Thiên Lương" not in d["tu_hoa_phai"]["ten"]
        assert "Thiên Lương" not in d["tu_hoa_phai"]["nguon"]


def test_default_after_tet_2027_has_empty_year_note(monkeypatch):
    monkeypatch.setattr(from_birth, "_bay_gio_vn", lambda: datetime(2027, 2, 10, 10, 0))
    client = _client()

    r = client.get(
        "/api/tu-vi/luu-nien-12-thang",
        params={"at": "1990-05-15T10:30", "gender": "nam"},
    )
    assert r.status_code == 200, r.text
    d = r.json()

    _assert_clean_public_payload(d)
    assert d["nam_am_lich"] == 2027
    assert d["can_chi_nam"] == "Đinh Mùi"
    assert d["year_note_vi"] == ""
