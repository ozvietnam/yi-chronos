"""Bảng đổi giờ đồng hồ 1943–1975 (ADR-0032): so với SỔ MÚI GIỜ của máy và với BẢNG CỦA SÁCH, không so máy với chính nó."""
from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from core import doi_gio

SG = ZoneInfo("Asia/Ho_Chi_Minh")


def _moi_trua(tu: int, den: int):
    d = datetime(tu, 1, 1, 12)
    while d.year <= den:
        yield d
        d += timedelta(days=1)


def test_mien_nam_khop_so_mui_gio_tung_ngay():
    """Mốc chính của miền Nam = sổ múi giờ quốc tế (Asia/Ho_Chi_Minh) trừ đi múi giờ thứ 7, từng ngày 1912–1990."""
    lech = []
    for d in _moi_trua(1912, 1990):
        theo_so = int(d.replace(tzinfo=SG).utcoffset().total_seconds() // 3600) - 7
        if doi_gio.tra(d, "nam")["tru"] != theo_so:
            lech.append((d.date().isoformat(), doi_gio.tra(d, "nam")["tru"], theo_so))
    assert lech == []


# Ba quãng mà bảng của «Tử Vi Hàm Số» / Vô Long nói khác sổ múi giờ. Ngoài ba quãng này hai bên phải trùng nhau.
_QUANG_SACH_NOI_KHAC = [
    (datetime(1945, 3, 15), datetime(1945, 4, 1)),
    (datetime(1945, 9, 2), datetime(1947, 4, 1)),
    (datetime(1975, 5, 1), datetime(1975, 6, 13)),
]


def test_sach_noi_khac_o_dung_ba_quang_va_khong_bi_bo():
    for d in _moi_trua(1940, 1980):
        ket = doi_gio.tra(d, "nam")
        sach = doi_gio.tru_theo_sach(d)
        trong_quang = any(a <= d < b for a, b in _QUANG_SACH_NOI_KHAC)
        if trong_quang:
            assert ket["tru"] != sach, d
            assert sach in ket["khac"], f"{d}: lời sách ({sach}) phải nằm trong khả năng khác, không được bỏ"
            assert not ket["chac"] and ket["ly_do"]
        else:
            assert ket["tru"] == sach, d


def test_hai_mien_khac_nhau_1960_1975():
    d = datetime(1970, 6, 15, 7, 30)
    assert doi_gio.tra(d, "nam") == {**doi_gio.tra(d, "nam"), "tru": 1, "khac": [], "chac": True, "can_mien": True}
    assert doi_gio.tra(d, "bac")["tru"] == 0 and doi_gio.tra(d, "bac")["chac"]
    chua_biet = doi_gio.tra(d)
    assert (chua_biet["tru"], chua_biet["khac"], chua_biet["chac"]) == (1, [0], False)
    assert "vĩ tuyến 17" in chua_biet["ly_do"]


def test_mien_bac_sau_1954_khong_doi():
    for d in _moi_trua(1955, 1980):
        ket = doi_gio.tra(d, "bac")
        assert (ket["tru"], ket["khac"]) == (0, []), d


@pytest.mark.parametrize("nam", [1930, 1942, 1976, 1990, 2020])
def test_ngoai_1943_1975_khong_dinh(nam):
    ket = doi_gio.tra(datetime(nam, 6, 15, 8), None)
    assert ket == {"tru": 0, "khac": [], "chac": True, "can_mien": False, "ly_do": ""}
    assert not doi_gio.nam_co_doi_gio(nam)


def test_gio_nhat_lui_qua_nua_dem():
    d = datetime(1945, 6, 10, 0, 30)
    assert doi_gio.tra(d, "nam")["tru"] == 2
    assert doi_gio.gio_lap_la(d, 2) == datetime(1945, 6, 9, 22, 30)


def test_mien_la_thi_bao_loi():
    with pytest.raises(ValueError):
        doi_gio.tra(datetime(1970, 1, 1), "trung")
