"""Dụng thần, hỉ thần, kỵ thần theo «Dự đoán theo Tứ trụ» (Thiệu Vĩ Hoa), tr. 376–398.

`BANG_SACH` chép tay từ tr. 378–381 và 384, 386: cách × nhật chủ vượng hay nhược × nhóm nào nhiều →
dụng thần bậc một, rồi bậc "không có thì lấy". Máy bị so với bảng này trên các lá dựng sẵn số độ.
"""
from __future__ import annotations

import random
from collections import Counter
from datetime import datetime

import pytest

from engine.bat_tu import cast_bat_tu
from engine.bat_tu.constants import STEM_ELEMENT
from engine.bat_tu.dieu_hau_bang import BANG_DIEU_HAU, CHI_CUA_THANG, tra_dieu_hau
from engine.bat_tu.do_vuong import hanh_theo_nhom
from engine.bat_tu.dung_than import (
    CHO_SACH_LECH,
    LOI_HY_KY,
    SO_DUNG_THAN,
    chon_dung_than,
    classify_elements_role,
)

T, A, TT, TA, Q = "ti_kiep", "an", "thuc_thuong", "tai", "quan_sat"
NHOM = (T, A, TT, TA, Q)

# (nhóm cách, vượng/nhược, nhóm nhiều) → (bậc một, bậc hai hoặc None, trang). Bậc có nhiều nhóm = sách viết "hoặc".
BANG_SACH = {
    ("tai", "vuong", T): ((Q,), (TT,), 378), ("tai", "vuong", A): ((TA,), (TT,), 378),
    ("tai", "vuong", TT): ((TA,), None, 378), ("tai", "nhuoc", TA): ((T,), None, 378),
    ("tai", "nhuoc", TT): ((A,), (T,), 378), ("tai", "nhuoc", Q): ((T,), (A,), 378),
    ("quan", "vuong", T): ((Q,), (TT,), 378), ("quan", "vuong", A): ((TA,), (Q,), 379),
    ("quan", "vuong", TT): ((A,), (TA,), 379), ("quan", "nhuoc", TA): ((T,), (A,), 379),
    ("quan", "nhuoc", Q): ((A,), (T,), 379), ("quan", "nhuoc", TT): ((A,), None, 379),
    ("an", "vuong", T): ((Q,), (TT,), 379), ("an", "vuong", TA): ((Q,), None, 379),
    ("an", "vuong", A): ((TA,), (TT,), 379), ("an", "nhuoc", TT): ((A,), (T,), 379),
    ("an", "nhuoc", Q): ((A,), (T,), 379), ("an", "nhuoc", TA): ((T,), (A,), 379),
    ("thuong", "vuong", T): ((Q,), None, 380), ("thuong", "vuong", A): ((TA,), (Q,), 380),
    ("thuong", "nhuoc", TT): ((A,), (T,), 380), ("thuong", "nhuoc", TA): ((T,), (A,), 380),
    ("thuong", "nhuoc", Q): ((A,), (T,), 380),
    ("sat", "vuong", T): ((Q,), (TA,), 380), ("sat", "vuong", A): ((TA,), (Q, TT), 380),
    ("sat", "vuong", Q): ((TT,), None, 380), ("sat", "nhuoc", TA): ((T,), (A,), 380),
    ("sat", "nhuoc", Q): ((A,), (T,), 380), ("sat", "nhuoc", TT): ((A,), (T,), 380),
    ("thuc", "vuong", T): ((Q,), (TT, TA), 380), ("thuc", "vuong", A): ((TA,), (Q, TT), 380),
    ("thuc", "vuong", TA): ((Q,), (TT,), 381), ("thuc", "nhuoc", TA): ((A,), (T,), 381),
    ("thuc", "nhuoc", TT): ((A,), (T,), 381), ("thuc", "nhuoc", Q): ((A, T), None, 384),
    ("loc", "vuong", T): ((Q,), None, 386), ("loc", "vuong", A): ((TA,), None, 386),
    ("loc", "vuong", Q): ((TA,), None, 386), ("loc", "nhuoc", TA): ((T,), None, 386),
    ("loc", "nhuoc", Q): ((A,), None, 386), ("loc", "nhuoc", TT): ((A, T), None, 386),
    ("nhan", "vuong", TA): ((Q,), None, 386), ("nhan", "vuong", Q): ((TA,), None, 386),
    ("nhan", "vuong", TT): ((TA,), None, 386), ("nhan", "vuong", T): ((Q,), None, 386),
    ("nhan", "vuong", A): ((TA,), None, 386),
}
TEN_CACH = {"tai": "Chính Tài cách (正財格)", "quan": "Chính Quan cách (正官格)", "an": "Chính Ấn cách (正印格)",
            "thuong": "Thương Quan cách (傷官格)", "sat": "Thất Sát cách (七殺格)", "thuc": "Thực Thần cách (食神格)",
            "loc": "Kiến Lộc cách (建祿格)", "nhan": "Kình Dương cách (羊刃格)"}


def _la_dung_san(nhom_cach: str, than: str, nhieu: str, vang: tuple[str, ...] = ()) -> tuple[dict, dict]:
    """Lá giả chỉ gồm số độ năm nhóm: nhóm `nhieu` nhiều nhất, các nhóm trong `vang` bằng 0."""
    if than == "vuong":
        do = {T: 60.0, A: 50.0, TT: 30.0, TA: 30.0, Q: 30.0}
    else:
        do = {T: 30.0, A: 20.0, TT: 40.0, TA: 40.0, Q: 40.0}
    do[nhieu] = 90.0
    for n in vang:
        do[n] = 0.0
    danh_gia = {"day_master_element": "mộc", "strength_tag": "strong" if than == "vuong" else "weak",
                "do_theo_nhom": do, "hanh_theo_nhom": hanh_theo_nhom("mộc")}
    return danh_gia, {"cach_name": TEN_CACH[nhom_cach], "nhom_cach": nhom_cach}


def _role(nhom: str) -> str:
    return {T: "self", A: "seal", TT: "output", TA: "wealth", Q: "pressure"}[nhom]


@pytest.mark.parametrize("khoa", sorted(BANG_SACH))
def test_bac_mot_theo_bang_sach(khoa):
    nhom_cach, than, nhieu = khoa
    bac1, _, trang = BANG_SACH[khoa]
    d = chon_dung_than(danh_gia=_la_dung_san(*khoa)[0], cach_cuc=_la_dung_san(*khoa)[1])
    assert d["dung_than_role"] in {_role(n) for n in bac1}, (khoa, d["dung_than_reason"])
    assert d["trang"] == trang and d["truong_hop"]["sach_co_ke"]
    assert f"tr. {trang}" in d["dung_than_reason"] and d["loi_sach"]


@pytest.mark.parametrize("khoa", sorted(k for k, v in BANG_SACH.items() if v[1]))
def test_khong_co_bac_mot_thi_lay_bac_hai(khoa):
    bac1, bac2, _ = BANG_SACH[khoa]
    dg, cc = _la_dung_san(*khoa, vang=bac1)
    d = chon_dung_than(danh_gia=dg, cach_cuc=cc)
    assert d["dung_than_role"] in {_role(n) for n in bac2}, (khoa, d["dung_than_reason"])
    assert "không có" in d["dung_than_reason"]


def test_cach_chinh_quan_nhuoc_khong_lay_thuc_thuong():
    """Tr. 379: «cách chính quan không được lấy thực, thương làm dụng thần»."""
    for vang in ((), (A,), (A, T)):
        dg, cc = _la_dung_san("quan", "nhuoc", Q, vang=vang)
        assert chon_dung_than(danh_gia=dg, cach_cuc=cc)["dung_than_role"] != "output"


def test_ca_hai_bac_deu_vang_thi_van_lay_va_noi_ro():
    """Tr. 377: lá không có hành ấy vẫn lấy làm dụng thần được, trông vào tuế vận bổ lại."""
    dg, cc = _la_dung_san("sat", "nhuoc", TA, vang=(T, A))
    d = chon_dung_than(danh_gia=dg, cach_cuc=cc)
    assert d["dung_khong_co_trong_la"] and d["dung_than_role"] == "self" and "tr. 377" in d["dung_than_reason"]


def test_truong_hop_sach_khong_ke_thi_noi_la_khong_ke():
    dg, cc = _la_dung_san("tai", "vuong", TA)        # cách tài, vượng, tài nhiều: sách không kê
    d = chon_dung_than(danh_gia=dg, cach_cuc=cc)
    assert not d["truong_hop"]["sach_co_ke"] and "Sách không kê" in d["dung_than_reason"]
    assert any("378–381" in str(x["trang"]) for x in CHO_SACH_LECH)


def test_so_dung_than_khong_tu_mau_thuan():
    assert len(SO_DUNG_THAN) >= 45
    for x in SO_DUNG_THAN:
        assert 378 <= x["trang"] <= 386 and x["loi_sach"]
        bac1 = set(x["dung"][0])
        assert all(n in NHOM for bac in x["dung"] for n in bac)
        if x["van_tot"] is not None and x["van_xau"] is not None:
            assert not set(x["van_tot"]) & set(x["van_xau"]), x
        if x["van_xau"]:
            assert not bac1 & set(x["van_xau"]), x          # dụng thần không nằm trong vận xấu
        # nhật chủ nhược thì dụng thần là ấn, tỉ kiếp; vượng thì là ba nhóm còn lại (trừ cách quan, thực thương nhiều)
        if x["than"] == "nhuoc":
            assert bac1 <= {A, T}, x
        elif (x["nhom_cach"], x["nhieu"]) != ("quan", TT):
            assert bac1 <= {TT, TA, Q}, x
    assert "hỷ thần" in LOI_HY_KY and "kỵ thần" in LOI_HY_KY


def test_van_tot_van_xau_chep_tu_sach():
    """Vài dòng chép tay từ tr. 383–385."""
    def dong(nhom_cach, than, nhieu):
        return next(x for x in SO_DUNG_THAN if (x["nhom_cach"], x["than"], x["nhieu"]) == (nhom_cach, than, nhieu))
    x = dong("tai", "vuong", A)      # «Gặp tài vận là tốt nhất… Vận gặp ấn, tỉ, quan, sát là xấu.»
    assert x["van_tot"] == [TA, TT] and set(x["van_xau"]) == {A, T, Q} and x["trang_van"] == 383
    x = dong("an", "vuong", A)       # «Gặp vận thực thương tài là tốt, gặp vận quan sát ấn tỉ thì xấu.»
    assert set(x["van_tot"]) == {TT, TA} and set(x["van_xau"]) == {Q, A, T}
    x = dong("sat", "vuong", Q)      # «Gặp các vận thực thương là tốt. Gặp các vận quan ấn là xấu.»
    assert x["van_tot"] == [TT] and set(x["van_xau"]) == {Q, A} and x["trang_van"] == 384
    x = dong("thuong", "nhuoc", TT)  # «Gặp các vận quan, ấn là tốt, gặp các vận thực, thương, tài là xấu.»
    assert set(x["van_tot"]) == {Q, A} and set(x["van_xau"]) == {TT, TA} and x["trang_van"] == 385


def test_vai_cua_nam_hanh():
    assert classify_elements_role("thủy") == {"thủy": "self", "kim": "seal", "mộc": "output", "hỏa": "wealth", "thổ": "pressure"}


# ─── Bảng điều hầu (tr. 391–397) ─────────────────────────────────────────────

def test_bang_dieu_hau_du_120_o():
    assert len(BANG_DIEU_HAU) == 120
    assert CHI_CUA_THANG[0] == "Dần" and CHI_CUA_THANG[11] == "Sửu"
    for (can, thang), (cac_can, loi, trang) in BANG_DIEU_HAU.items():
        assert can in STEM_ELEMENT and 1 <= thang <= 12 and 391 <= trang <= 397
        assert cac_can and all(c in STEM_ELEMENT for c in cac_can) and loi
        assert loi.lower().replace("kỉ", "kỷ").startswith(cac_can[0].lower()), (can, thang, loi)


def test_bang_dieu_hau_chep_tay_tu_anh_trang_394():
    """Mười hai tháng của can Kỷ và sáu tháng đầu của can Canh, đọc từ ảnh trang 394."""
    ky = ["Bính Canh Giáp", "Giáp Quý Bính", "Bính Quý Giáp", "Quý Bính", "Quý Bính", "Quý Bính",
          "Bính Quý", "Bính Quý", "Giáp Bính Quý", "Bính Giáp Mậu", "Bính Giáp Mậu", "Bính Giáp Mậu"]
    canh = ["Mậu Giáp Bính Nhâm Đinh", "Đinh Giáp Bính Canh", "Giáp Đinh Nhâm Quý", "Nhâm Bính Đinh Mậu",
            "Nhâm Quý", "Đinh Giáp"]
    for i, chuoi in enumerate(ky, start=1):
        assert BANG_DIEU_HAU[("Kỷ", i)][0] == tuple(chuoi.split()), i
    for i, chuoi in enumerate(canh, start=1):
        assert BANG_DIEU_HAU[("Canh", i)][0] == tuple(chuoi.split()), i
    assert BANG_DIEU_HAU[("Kỷ", 4)][1] == "quý, bính. Điều hầu là trên hết, Quý là tốt nhất."
    o = tra_dieu_hau("Kỷ", "Tỵ")            # tháng tư là tháng Tỵ
    assert o["thang"] == 4 and o["cac_can"] == ["Quý", "Bính"] and o["trang"] == 394


# ─── Trên lá thật ────────────────────────────────────────────────────────────

def test_nhieu_la_dung_hy_ky_khong_dam_nhau():
    rd = random.Random(20261223)
    vai, pp = Counter(), Counter()
    for _ in range(600):
        dt = datetime(rd.randint(1935, 2020), rd.randint(1, 12), rd.randint(1, 28), rd.randint(0, 23), rd.randint(0, 59))
        r = cast_bat_tu(birth_datetime_local=dt.isoformat(timespec="minutes"), gender=rd.choice(["nam", "nữ"]))
        d = r["dung_than"]
        bo_ba = {d["dung_than_element"], d["hy_than_element"], d["ky_than_element"]}
        assert len(bo_ba) == 3, (dt, d["dung_than_reason"])
        assert d["ky_than_element"] not in [x["element"] for x in d["van_tot"]]
        assert d["hy_than_element"] not in [x["element"] for x in d["van_xau"]]
        assert d["dung_than_element"] not in [x["element"] for x in d["van_xau"]]
        assert d["trang"] and d["loi_sach"] and d["nguon"] and "tr." in d["dung_than_reason"]
        assert d["dieu_hau"] and d["dieu_hau"]["trang"] and "không rõ" in d["dieu_hau"]["ghi_chu"]
        if d["phuong_phap"] == "cách phổ thông":
            if d["strength_tag"] == "weak":
                assert d["dung_than_role"] in ("seal", "self")
            assert d["thu_tu"] and sum(1 for x in d["thu_tu"] if x["duoc_chon"]) == 1
        else:
            assert r["extreme_pattern"]["dung_than_element"] == d["dung_than_element"]
        vai[d["dung_than_role"]] += 1
        pp[d["phuong_phap"]] += 1
    assert len(vai) == 5 and max(vai.values()) / 600 < 0.6
    assert pp["cách phổ thông"] / 600 > 0.85
