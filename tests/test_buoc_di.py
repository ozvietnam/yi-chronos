"""Sổ đếm bước đi (ADR-0030): đếm đúng, không giữ thứ nhận ra người, khách không xem được bảng."""
from __future__ import annotations

import sqlite3
from datetime import date

import pytest
from fastapi.testclient import TestClient

from api.main import app
from engine import buoc_di

P1, P2 = "a1b2c3d4e5f6", "zz99zz99zz99"


@pytest.fixture
def so(monkeypatch, tmp_path):
    monkeypatch.setattr(buoc_di, "SO", tmp_path / "buoc_di.sqlite3")
    monkeypatch.setattr(buoc_di, "_hom_nay", lambda: date(2026, 12, 24))
    return tmp_path / "buoc_di.sqlite3"


def _luot(ket, ma):
    return next(b["luot"] for b in ket["buoc"] if b["ma"] == ma)


def test_moi_phien_moi_buoc_tinh_mot_lan(so):
    for _ in range(3):
        assert buoc_di.ghi(P1, "mo_trang", "dt", "ban-be")
    buoc_di.ghi(P2, "mo_trang", "mt")
    buoc_di.ghi(P1, "thay_la_so", "dt", "ban-be")
    ket = buoc_di.tong_ket()
    assert (_luot(ket, "mo_trang"), _luot(ket, "thay_la_so"), _luot(ket, "dang_ky")) == (2, 1, 0)
    assert ket["buoc"][0]["dien_thoai"] == 1
    assert {"nguon": "ban-be", "luot": 1, "thay_la_so": 1} in ket["nguon"]
    assert [b["ma"] for b in ket["buoc"]] == list(buoc_di.BUOC)


@pytest.mark.parametrize("phien,buoc", [(P1, "buoc_la"), ("", "mo_trang"), ("NGẮN", "mo_trang"), ("a" * 33, "mo_trang")])
def test_du_lieu_la_thi_bo(so, phien, buoc):
    assert buoc_di.ghi(phien, buoc) is False
    assert sum(b["luot"] for b in buoc_di.tong_ket()["buoc"]) == 0


def test_so_khong_co_cot_nao_nhan_ra_nguoi(so):
    buoc_di.ghi(P1, "mo_trang", "máy lạ", "1990-03-14T08:30 Nguyễn Văn A")
    with sqlite3.connect(so) as db:
        assert {c[1] for c in db.execute("PRAGMA table_info(buoc_di)")} == {"phien", "buoc", "ngay", "may", "nguon"}
        assert {c[1] for c in db.execute("PRAGMA table_info(gop_y)")} == {"id", "ngay", "danh_gia", "loi", "o_dau"}
        assert db.execute("SELECT may, nguon FROM buoc_di").fetchall() == [("", "")]   # chữ tự do không lọt vào sổ


def test_dong_qua_han_tu_xoa(so, monkeypatch):
    monkeypatch.setattr(buoc_di, "_hom_nay", lambda: date(2026, 1, 1))
    buoc_di.ghi(P1, "mo_trang")
    monkeypatch.setattr(buoc_di, "_hom_nay", lambda: date(2026, 12, 24))
    buoc_di.ghi(P2, "mo_trang")
    with sqlite3.connect(so) as db:
        assert db.execute("SELECT phien FROM buoc_di").fetchall() == [(P2,)]


def test_duong_ghi_mo_cho_khach_bang_xem_chi_chu(so, users_db):
    c = TestClient(app)
    assert c.post("/api/buoc", json={"phien": P1, "buoc": "mo_trang", "may": "dt"}).status_code == 204
    assert c.post("/api/buoc", json={"phien": P1, "buoc": "khong_co"}).status_code == 204
    assert c.post("/api/gop-y", json={"danh_gia": "kho_hieu", "loi": "Chữ nhỏ quá"}).status_code == 200
    assert c.post("/api/gop-y", json={"danh_gia": ""}).status_code == 400
    assert c.get("/api/admin/buoc").status_code == 401


def test_chu_trang_xem_duoc_bang(so, as_owner):
    buoc_di.ghi(P1, "mo_trang")
    buoc_di.ghi_gop_y("de_hieu", "  Hay  ", "trang-chu")
    ket = TestClient(app).get("/api/admin/buoc?so_ngay=7").json()
    assert _luot(ket, "mo_trang") == 1
    assert ket["gop_y"] == [{"ngay": "2026-12-24", "danh_gia": "de_hieu", "loi": "Hay", "o_dau": "trang-chu"}]


def test_gui_qua_nhieu_thi_ngung_ghi_ma_khong_bao_loi(so, monkeypatch):
    from engine import ratelimit
    monkeypatch.setattr(ratelimit, "allow", lambda *a, **k: False)
    c = TestClient(app)
    assert c.post("/api/buoc", json={"phien": P1, "buoc": "mo_trang"}).status_code == 204
    assert c.post("/api/gop-y", json={"danh_gia": "de_hieu"}).status_code == 429
    assert _luot(buoc_di.tong_ket(), "mo_trang") == 0


def test_so_hong_thi_khach_khong_thay_loi(so, monkeypatch):
    def hong(*a, **k):
        raise sqlite3.OperationalError("database is locked")
    monkeypatch.setattr(buoc_di, "ghi", hong)
    assert TestClient(app).post("/api/buoc", json={"phien": P1, "buoc": "mo_trang"}).status_code == 204
