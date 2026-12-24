"""Bảng đổi giờ đồng hồ 1943–1975 (ADR-0033): so với SỔ MÚI GIỜ của máy và với BẢNG CỦA SÁCH, không so máy với chính nó."""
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


# ───────────── cửa lùi giờ cho mọi lá số (ADR-0040) ─────────────

G = doi_gio.gio_chuan


def test_gio_chuan_khop_so_mui_gio_nguoi_mien_nam():
    """Khách nói sinh ở miền Nam: từng ngày 1943–1975, giờ lập lá = đúng thời điểm ấy đọc theo múi giờ thứ 7 trong SỔ MÚI GIỜ QUỐC TẾ."""
    for d in _moi_trua(1943, 1975):
        mui = doi_gio.mui_dung(d, doi_gio.MUI_TAM)
        if d >= datetime(1975, 6, 13) or doi_gio.xet(d, mui)["can_hoi"]:
            continue
        theo_so = d.replace(tzinfo=SG).astimezone(ZoneInfo("Asia/Bangkok")).replace(tzinfo=None)
        assert datetime.fromisoformat(G(d.isoformat(), mui)).replace(tzinfo=None) == theo_so, d


def test_gio_chuan_mien_bac_1960_1975_khong_lui():
    for d in _moi_trua(1960, 1974):
        assert G(d.isoformat(), doi_gio.MUI_BAY)[:19] == d.isoformat()


def test_lui_hai_lan_van_la_mot_lan():
    for s in ("1970-06-15T07:30", "1944-01-01T00:10", "1943-01-01T00:10", "1945-06-15T01:00"):
        for m in (None, doi_gio.MUI_TAM, doi_gio.MUI_BAY):
            mot = G(s, m)
            assert all(G(mot, m2) == mot for m2 in (None, m)) and (mot == s or mot.endswith("+07:00"))


def test_lui_qua_nua_dem_thi_lui_ca_ngay():
    assert G("1970-06-15T00:30", doi_gio.MUI_TAM) == "1970-06-14T23:30:00+07:00"
    assert G("1970-01-01T00:30", doi_gio.MUI_TAM) == "1969-12-31T23:30:00+07:00"


def test_ngoai_quang_ay_hay_ngoai_viet_nam_thi_tra_nguyen_chuoi():
    for s, m in (("1988-06-05T23:30", None), ("1988-06-05T23:30", doi_gio.MUI_TAM), ("1942-06-05T23:30", None), ("1970-06-15", doi_gio.MUI_TAM),
                 ("1970-06-15T07:30", "America/New_York"), ("không đọc được", None), ("", None)):
        assert G(s, m) == s


def test_cau_tra_loi_cu_khong_hop_ngay_sinh_moi_thi_bo():
    """Khách nói "miền Nam" cho 1970 rồi sửa năm sinh thành 1944 hay 1990: câu trả lời cũ không được kéo theo."""
    assert G("1990-06-15T07:30", doi_gio.MUI_TAM) == "1990-06-15T07:30"
    assert G("1945-06-15T07:30", doi_gio.MUI_TAM) == G("1945-06-15T07:30") == "1945-06-15T05:30:00+07:00"
    assert doi_gio.mui_hien_tai(doi_gio.MUI_TAM) == doi_gio.MUI_CHUNG and doi_gio.mui_hien_tai("Asia/Tokyo") == "Asia/Tokyo"


def test_chua_noi_mien_thi_hoi_chu_khong_doan():
    hoi = doi_gio.xet(datetime(1970, 6, 15, 7, 30))
    assert hoi["can_hoi"] and hoi["tru"] == 0 and [m for _, m in hoi["lua_chon"]] == [doi_gio.MUI_TAM, doi_gio.MUI_BAY]
    assert doi_gio.xet(datetime(1950, 6, 15))["can_hoi"]                      # vùng Pháp kiểm soát / vùng kháng chiến
    assert not doi_gio.xet(datetime(1970, 6, 15), doi_gio.MUI_TAM)["can_hoi"]
    assert not doi_gio.xet(datetime(1944, 6, 15))["can_hoi"] and not doi_gio.xet(datetime(1990, 6, 15))["can_hoi"]


def test_ten_tinh_noi_thay_duoc_mien_1954_1975():
    assert G("1970-06-15T07:30", None, "nam").startswith("1970-06-15T06:30") and G("1970-06-15T07:30", None, "bac").startswith("1970-06-15T07:30")
    assert G("1950-06-15T07:30", None, "nam") == "1950-06-15T07:30:00+07:00"            # trước 1954 tên tỉnh không nói được vùng nào giữ
