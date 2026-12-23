"""Nạp âm, thai nguyên, cung mệnh theo «Dự đoán theo Tứ trụ» (Thiệu Vĩ Hoa), tr. 260–264, 290–292.

Test chép phép của SÁCH và các ví dụ sách làm sẵn, không so máy với chính nó.
"""
from __future__ import annotations

import random
from collections import Counter
from datetime import datetime

import pytest

from engine.bat_tu import cast_bat_tu
from engine.bat_tu import lay_cung as L
from engine.bat_tu.compatibility import NAP_AM_MAP
from engine.bat_tu.constants import EARTHLY_BRANCHES as CHI
from engine.bat_tu.constants import HEAVENLY_STEMS as CAN


def test_bang_nap_am_khop_vi_du_sach_va_bang_thu_hai():
    """tr. 260: Giáp Tý 1924, Ất Sửu 1925 «đều là mệnh Hải trung kim»; tr. 290–291: Tân Mão mộc, Tân Mùi thổ,
    Bính Tý thuỷ, Tân Tỵ kim. Bảng thứ hai trong mã (hợp hôn) chép độc lập, phải cùng hành ở cả 60 ô."""
    assert L.nap_am("Giáp", "Tý")["ten"] == L.nap_am("Ất", "Sửu")["ten"] == "Hải trung kim"
    assert [L.nap_am(c, z)["hanh"] for c, z in (("Tân", "Mão"), ("Tân", "Mùi"), ("Bính", "Tý"), ("Tân", "Tỵ"))] == [
        "mộc", "thổ", "thủy", "kim"]
    assert len(L.NAP_AM_SACH) == 30 and len({ten for _, ten in L.NAP_AM_SACH}) == 30
    assert Counter(h for h, _ in L.NAP_AM_SACH) == {h: 6 for h in ("kim", "mộc", "thủy", "hỏa", "thổ")}
    for h, ten in L.NAP_AM_SACH:
        assert ten.lower().startswith(h) or ten == "Hải trung kim", ten
    for i in range(60):
        cap = (CAN[i % 10], CHI[i % 12])
        assert L.so_hoa_giap(*cap) == i
        assert L.nap_am(*cap)["hanh"] == NAP_AM_MAP[cap], cap
    with pytest.raises(ValueError):
        L.so_hoa_giap("Giáp", "Sửu")


def test_thai_nguyen_hai_vi_du_cua_sach():
    """tr. 290: «sinh tháng canh tí năm 1991 … thai nguyên là tân mão»; tr. 291: «sinh tháng dần năm bính tí, thai
    nguyên là tân tị» (năm Bính, tháng Dần là Canh Dần)."""
    assert L.thai_nguyen("Canh", "Tý") == ("Tân", "Mão")
    assert L.thai_nguyen("Canh", "Dần") == ("Tân", "Tỵ")


def test_cung_menh_vi_du_cua_sach_va_phep_dem_tay():
    """tr. 291: «sinh giờ mùi, ngày 21 tháng 11 năm 1991 … mậu tuất là cung mệnh». Rồi đếm lại bằng tay đúng lời
    sách cho cả 144 cặp tháng, giờ: Tý là tháng giêng đếm ngược; đặt giờ sinh vào đó, đếm thuận tới giờ Mão."""
    assert L.cung_menh("Tý", "Mùi", "Tân") == ("Mậu", "Tuất")
    thang_gieng_den_chap = ("Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi", "Tý", "Sửu")
    for so_thang, chi_thang in enumerate(thang_gieng_den_chap, start=1):
        cho = CHI.index("Tý")
        for _ in range(so_thang - 1):
            cho = (cho - 1) % 12
        for chi_gio in CHI:
            vi_tri, gio = cho, CHI.index(chi_gio)
            while CHI[gio] != "Mão":
                vi_tri, gio = (vi_tri + 1) % 12, (gio + 1) % 12
            assert L.cung_menh(chi_thang, chi_gio, "Giáp")[1] == CHI[vi_tri], (chi_thang, chi_gio)
    # Can theo phép lấy tháng: năm Giáp, Kỷ khởi Bính Dần.
    assert L.cung_menh("Dần", "Mão", "Giáp") == ("Bính", "Tý") and L.cung_menh("Tý", "Mão", "Kỷ") == ("Bính", "Dần")


def test_la_tron_cua_vi_du_sach():
    """Người sinh giờ Mùi ngày 21 tháng 11 âm lịch năm Tân Mùi (26/12/1991): tháng Canh Tý. Một lá mà gom cả hai ví
    dụ của sách: thai nguyên Tân Mão, cung mệnh Mậu Tuất; và sách luận «mộc khắc thổ thì không có lợi cho mệnh»."""
    st = cast_bat_tu(birth_datetime_local="1991-12-26T14:00", gender="nam")
    p = st["tu_tru"]["pillars"]
    assert (p["year"]["stem"], p["year"]["branch"], p["month"]["stem"], p["month"]["branch"], p["hour"]["branch"]) == (
        "Tân", "Mùi", "Canh", "Tý", "Mùi")
    lc = st["lay_cung"]
    assert (lc["thai_nguyen"]["can"], lc["thai_nguyen"]["chi"]) == ("Tân", "Mão")
    assert (lc["cung_menh"]["can"], lc["cung_menh"]["chi"]) == ("Mậu", "Tuất")
    assert lc["menh_nam"]["ten"] == "Thổ bên đường" and lc["thai_nguyen"]["ten"] == "Mộc tùng, bách"
    assert [x["ma"] for x in lc["thai_nguyen"]["loi_sach"]] == ["tn_khac_menh"]
    assert "mộc khắc thổ" in lc["thai_nguyen"]["loi_sach"][0]["vi_sao"]
    assert lc["cung_menh"]["loi_cung"] == {"cau": L.LOI_MUOI_HAI_CUNG["Tuất"][0], "trang": 292}


def test_muoi_hai_cung_du_va_co_trang():
    assert list(L.LOI_MUOI_HAI_CUNG) == list(CHI)
    for chi, (cau, trang) in L.LOI_MUOI_HAI_CUNG.items():
        assert cau.startswith("Cung ") and "Sao thiên" in cau and trang in (291, 292), chi
    assert len({cau.split(":")[1].split(",")[0] for cau, _ in L.LOI_MUOI_HAI_CUNG.values()}) == 12, "mười hai sao khác nhau"


def _dem(n: int, hat: int):
    rd = random.Random(hat)
    ma, cung, tn = Counter(), Counter(), Counter()
    for _ in range(n):
        dt = datetime(rd.randint(1930, 2025), rd.randint(1, 12), rd.randint(1, 28), rd.randint(0, 23), rd.randint(0, 59))
        lc = cast_bat_tu(birth_datetime_local=dt.isoformat(timespec="minutes"), gender=rd.choice(("nam", "nữ")))["lay_cung"]
        for x in lc["thai_nguyen"]["loi_sach"] + lc["cung_menh"]["loi_sach"]:
            ma[x["ma"]] += 1
            assert x["cau"] and x["trang"] in (290, 291) and x["vi_sao"] and x["ty_le"] == L.TY_LE_PHAN_TRAM[x["ma"]]
        cung[lc["cung_menh"]["chi"]] += 1
        tn[(lc["thai_nguyen"]["can"], lc["thai_nguyen"]["chi"])] += 1
        assert set(lc["nap_am"]) == {"year", "month", "day", "hour"}
    return ma, cung, tn


def test_ty_le_ghi_canh_cau_khop_so_do_lai_va_khong_giong_nhau_o_moi_la():
    """Đo trên mẫu khác mẫu đã dùng để ghi số. Mười hai cung đều phải xuất hiện, không cung nào chiếm quá nửa."""
    n = 1200
    ma, cung, tn = _dem(n, 99)
    assert set(ma) == set(L.TY_LE_PHAN_TRAM)
    for k, v in L.TY_LE_PHAN_TRAM.items():
        assert abs(100 * ma[k] / n - v) <= 5, (k, 100 * ma[k] / n, v)
    assert set(cung) == set(CHI) and max(cung.values()) < n / 6
    assert len(tn) >= 50, "thai nguyên phải đổi theo tháng sinh"


def test_cau_de_lai_co_ly_do_va_khong_lot_vao_la():
    chu_de_lai = {x["cau"] for x in L.CAU_DE_LAI}
    assert len(chu_de_lai) == 4 and all(x["ly_do"] and x["trang"] == 291 for x in L.CAU_DE_LAI)
    st = cast_bat_tu(birth_datetime_local="1988-06-05T23:30", gender="nam")
    hien = [x["cau"] for k in ("thai_nguyen", "cung_menh") for x in st["lay_cung"][k]["loi_sach"]]
    assert not chu_de_lai & set(hien)
    assert "tưogn" not in " ".join(hien) and "tưogn" in L.BAN_IN_CM_XUNG, "sổ sửa lỗi in, vẫn giữ bản in để đối chiếu"
