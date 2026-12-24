"""Cổng "giờ trên giấy → giờ lập lá" (ADR-0040): đúng thứ màn hình cần, và giờ máy tìm ra điền lại hồ sơ vẫn ra đúng lá ấy."""
from __future__ import annotations

from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from core import doi_gio


@pytest.fixture(scope="module")
def c():
    from api.main import app
    return TestClient(app)


def goi(c, luc, mui=None):
    r = c.get("/api/gio-sinh/doi-gio", params={"luc": luc, **({"timezone": mui} if mui else {})})
    assert r.status_code == 200, r.text
    return r.json()


def test_chua_noi_mien_thi_hoi_hai_lua_chon(c):
    d = goi(c, "1970-06-15T00:30")
    assert d["can_hoi"] and d["tru"] == 0 and d["lap_la"] == "1970-06-15T00:30"
    assert [x["timezone"] for x in d["lua_chon"]] == [doi_gio.MUI_TAM, doi_gio.MUI_BAY] and d["ly_do"] and d["nguon"]


def test_noi_mien_nam_thi_lui_ca_ngay(c):
    d = goi(c, "1970-06-15T00:30", doi_gio.MUI_TAM)
    assert not d["can_hoi"] and d["tru"] == 1 and d["lap_la"] == "1970-06-14T23:30" and d["timezone"] == doi_gio.MUI_TAM


def test_1944_khong_hoi_va_bo_cau_tra_loi_khong_hop(c):
    d = goi(c, "1944-06-15T07:30", doi_gio.MUI_TAM)
    assert not d["can_hoi"] and d["lua_chon"] == [] and d["lap_la"] == "1944-06-15T06:30" and d["timezone"] == doi_gio.MUI_CHUNG


def test_quang_cac_nguon_noi_khac_thi_noi_ra(c):
    assert goi(c, "1946-06-15T07:30")["khac"] == [2]


def test_ngay_hong_bao_loi_de_hieu(c):
    r = c.get("/api/gio-sinh/doi-gio", params={"luc": "hôm qua"})
    assert r.status_code == 422 and "chưa đúng dạng" in r.json()["detail"]


def test_tren_giay_la_chieu_nguoc_cua_gio_chuan():
    """Máy tìm giờ sinh trả giờ lập lá; điền vào hồ sơ là giờ đồng hồ năm ấy, đưa qua cửa lùi giờ phải về đúng chỗ cũ."""
    d = datetime(1943, 1, 2, 5)
    while d.year < 1976:
        for mien in (None, "bac", "nam"):
            giay, mui = doi_gio.tren_giay(d, mien)
            assert doi_gio.gio_chuan(giay, mui)[:16] == d.isoformat()[:16], (d, mien, giay, mui)
        d += timedelta(days=9, hours=7)


def test_may_tim_gio_dua_ve_gio_tren_dong_ho_nam_ay(c):
    r = c.post("/api/gio-sinh/tim", json={"ngay": "1970-06-15", "gioi": "nam", "mien": "nam", "biet": {"kieu": "gan", "gio": "07:30"}})
    for u in r.json()["ung_vien"]:
        assert u["timezone"] == doi_gio.MUI_TAM
        assert datetime.fromisoformat(u["giay"]) - datetime.fromisoformat(u["ma"]) == timedelta(hours=1)


def test_app_nhan_tin_gui_lai_ho_so_khong_xoa_cau_tra_loi():
    """App nhắn tin chưa biết hỏi miền nên luôn gửi múi giờ chung: cùng ngày giờ sinh thì giữ câu khách đã trả lời ở trang."""
    from api.sync import _mui_giu
    cu = (1, "1970-06-15T07:30:00", doi_gio.MUI_TAM)
    assert _mui_giu(cu, "1970-06-15T07:30", doi_gio.MUI_CHUNG) == doi_gio.MUI_TAM
    assert _mui_giu(cu, None, doi_gio.MUI_CHUNG) == doi_gio.MUI_TAM
    assert _mui_giu(cu, "1971-06-15T07:30", doi_gio.MUI_CHUNG) == doi_gio.MUI_CHUNG
    assert _mui_giu(cu, "1970-06-15T07:30", doi_gio.MUI_BAY) == doi_gio.MUI_BAY
    assert _mui_giu(None, "1970-06-15T07:30", doi_gio.MUI_CHUNG) == doi_gio.MUI_CHUNG
