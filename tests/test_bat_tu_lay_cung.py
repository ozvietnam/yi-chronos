"""Nạp âm, thai nguyên, cung mệnh theo «Dự đoán theo Tứ trụ» (Thiệu Vĩ Hoa), tr. 260–264, 290–292.

Test chép phép của SÁCH và các ví dụ sách làm sẵn, không so máy với chính nó.
"""
from __future__ import annotations

import random
import re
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
            if x["ma"] == "tn_quy_nhan":
                assert "9,77%" in x["vi_sao"] and "30,00%" in x["vi_sao"]
        cung[lc["cung_menh"]["chi"]] += 1
        tn[(lc["thai_nguyen"]["can"], lc["thai_nguyen"]["chi"])] += 1
        assert set(lc["nap_am"]) == {"year", "month", "day", "hour"}
    return ma, cung, tn


def test_ty_le_ghi_canh_cau_khop_so_do_lai_va_khong_giong_nhau_o_moi_la():
    """Đo trên mẫu khác mẫu đã dùng để ghi số. Mười hai cung đều phải xuất hiện, không cung nào chiếm quá nửa."""
    n = 1200
    ma, cung, tn = _dem(n, 99)
    assert set(ma) == set(L.TY_LE_PHAN_TRAM)
    assert L.TY_LE_PHAN_TRAM == {"tn_sinh_menh": 21.39, "tn_khac_menh": 20.0, "tn_quy_nhan": 30.0, "cm_xung": 29.98}
    assert L.TY_LE_TN_QUY_NHAN_THIEU_4_TRU == 9.77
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


# ─── Chỗ sách khác nói khác: thiên ất quý nhân của can Canh ─────

def test_di_biet_thien_at_can_canh_chi_hien_cho_la_co_can_canh():
    """Thiệu Vĩ Hoa (tr. 294) theo «Uyên hải tử bình»: Canh, Tân ở Dần, Ngọ, và tự ghi «các sách nói khác nhau».
    «Dự báo theo Tử Bình» (tr. 95, bảng tr. 106): Giáp, Mậu, Canh ở Sửu, Mùi. Lá không có can Canh ở năm, ngày thì hai
    sách cho cùng kết quả, mục này phải trống."""
    from engine.bat_tu import di_biet_sach as D
    from engine.bat_tu.than_sat import THIEN_AT_QUY_NHAN

    assert THIEN_AT_QUY_NHAN["Canh"] == ("Dần", "Ngọ") and D.THIEN_AT_CANH_SACH_KHAC == ("Sửu", "Mùi")
    rd = random.Random(31)
    co = khong = 0
    for _ in range(400):
        dt = datetime(rd.randint(1930, 2025), rd.randint(1, 12), rd.randint(1, 28), rd.randint(0, 23), rd.randint(0, 59))
        st = cast_bat_tu(birth_datetime_local=dt.isoformat(timespec="minutes"), gender="nam")
        p = st["tu_tru"]["pillars"]
        dinh = "Canh" in (p["year"]["stem"], p["day"]["stem"])
        ds = [d for d in st["di_biet_sach"] if d["ma"] == "thien_at_can_canh"]
        assert bool(ds) == dinh
        co, khong = co + dinh, khong + (not dinh)
        for d in ds:
            assert d["sach_chuan"]["trang"] == 294 and d["sach_khac"]["trang"] == 95 and d["loi_tac_gia"]["trang"] == 294
            for t in ("year", "month", "day", "hour"):
                chi = p[t]["branch"]
                assert (f"{chi}" in d["sach_chuan"]["ket_qua"].split(":")[1]) == (chi in ("Dần", "Ngọ")), (t, chi)
                assert (f"{chi}" in d["sach_khac"]["ket_qua"].split(":")[1].split(".")[0]) == (chi in ("Sửu", "Mùi")), (t, chi)
            assert ("chỉ tra theo can ngày" in d["sach_khac"]["ket_qua"]) == (p["day"]["stem"] != "Canh")
    assert 50 <= co <= 110 and khong > 250, (co, khong)


# ─── Lời «Trích Thiên Tủy» nói khác sách làm chuẩn, xét trên từng lá ───

def _nhieu_la(n: int, hat: int):
    rd = random.Random(hat)
    for _ in range(n):
        dt = datetime(rd.randint(1930, 2025), rd.randint(1, 12), rd.randint(1, 28), rd.randint(0, 23), rd.randint(0, 59))
        gioi = rd.choice(("nam", "nữ"))
        yield gioi, cast_bat_tu(birth_datetime_local=dt.isoformat(timespec="minutes"), gender=gioi)


def test_vong_truong_sinh_can_am_theo_hai_sach():
    """Thiệu Vĩ Hoa (tr. 34, 73): can âm đi ngược, khởi ở Ngọ (Ất), Dậu (Đinh, Kỷ), Tý (Tân), Mão (Quý). «Trích Thiên Tủy»
    (tr. 31–32): can âm cùng vòng với can dương cùng hành, mộc sinh ở Hợi, đi thuận. Lá có can ngày dương thì hai sách như nhau."""
    vong = ["trường sinh", "mộc dục", "quan đái", "lâm quan", "đế vượng", "suy", "bệnh", "tử", "mộ", "tuyệt", "thai", "dưỡng"]
    chi12 = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
    khoi = {"Ất": ("Ngọ", "Hợi"), "Đinh": ("Dậu", "Dần"), "Kỷ": ("Dậu", "Dần"), "Tân": ("Tý", "Tỵ"), "Quý": ("Mão", "Thân")}
    dem = 0
    for _, st in _nhieu_la(200, 41):
        p = st["tu_tru"]["pillars"]
        muc = [d for d in st["di_biet_sach"] if d["ma"] == "truong_sinh_can_am"]
        nc = p["day"]["stem"]
        assert bool(muc) == (nc in khoi)
        if not muc:
            continue
        dem += 1
        for k, dau, chieu in (("sach_chuan", khoi[nc][0], -1), ("sach_khac", khoi[nc][1], 1)):
            chu = muc[0][k]["ket_qua"].lower().replace("quan đới", "quan đái")   # hai cách phiên một chữ
            assert f"khởi ở {dau.lower()}" in chu
            for t, ten in (("year", "năm"), ("month", "tháng"), ("day", "ngày"), ("hour", "giờ")):
                chi = p[t]["branch"]
                buoc = (chieu * (chi12.index(chi) - chi12.index(dau))) % 12
                assert re.search(rf"trụ {ten} {chi.lower()} là {vong[buoc]}[,.]", chu), (nc, k, ten, chi, chu)
    assert 70 <= dem <= 130


def test_hinh_hai_chi_hien_khi_la_co_cap_ay():
    """Bảng hình tr. 258–259, bảng hại tr. 257, chép tay thành cặp; «Trích Thiên Tủy» tr. 26 bỏ cả hai."""
    hinh = {frozenset(c) for c in (("Dần", "Tỵ"), ("Tỵ", "Thân"), ("Thân", "Dần"), ("Sửu", "Tuất"), ("Tuất", "Mùi"),
                                   ("Mùi", "Sửu"), ("Tý", "Mão"), ("Thìn",), ("Ngọ",), ("Dậu",), ("Hợi",))}
    hai = {frozenset(c) for c in (("Tý", "Mùi"), ("Sửu", "Ngọ"), ("Dần", "Tỵ"), ("Mão", "Thìn"), ("Thân", "Hợi"), ("Dậu", "Tuất"))}
    co = 0
    for _, st in _nhieu_la(200, 43):
        chi = [st["tu_tru"]["pillars"][t]["branch"] for t in ("year", "month", "day", "hour")]
        cap = [frozenset((chi[i], chi[j])) for i in range(4) for j in range(i + 1, 4)]
        n_hinh, n_hai = sum(c in hinh for c in cap), sum(c in hai for c in cap)
        muc = [d for d in st["di_biet_sach"] if d["ma"] == "hinh_hai"]
        assert bool(muc) == bool(n_hinh or n_hai), chi
        if muc:
            co += 1
            assert muc[0]["sach_chuan"]["ket_qua"].count(" và ") == n_hinh + n_hai, (chi, muc[0]["sach_chuan"]["ket_qua"])
    assert 60 <= co <= 170, co


def test_sao_nguoi_than_hai_sach_theo_gioi():
    """Nam: con là quan sát (Thiệu Vĩ Hoa tr. 501) hay thực thương (Nhậm Thiết Tiều tr. 114). Nữ: chồng là quan sát (tr. 464)
    hay dụng thần (tr. 132). Cha: thiên tài (tr. 433) hay ấn (tr. 112). Kết quả phải đổi theo lá."""
    khac_nhau = set()
    for gioi, st in _nhieu_la(120, 47):
        muc = {d["ma"]: d for d in st["di_biet_sach"]}
        assert "sao_cha" in muc
        assert ("sao_con_la_nam" in muc) == (gioi == "nam") and ("sao_chong_la_nu" in muc) == (gioi == "nữ")
        khac_nhau.add(muc["sao_cha"]["sach_khac"]["ket_qua"])
        assert not re.search(r"thực thần|thương quan|quan sát|chính quan|thất sát|tài", muc["sao_cha"]["sach_khac"]["ket_qua"])
        if gioi == "nam":
            a, b = (muc["sao_con_la_nam"][k]["ket_qua"] for k in ("sach_chuan", "sach_khac"))
            assert not re.search(r"\((thực thần|thương quan)\)", a) and not re.search(r"\((chính quan|thất sát)\)", b)
        else:
            assert f"hành {st['dung_than']['dung_than_element']}" in muc["sao_chong_la_nu"]["sach_khac"]["ket_qua"]
    assert len(khac_nhau) > 80


def test_cho_cac_sach_cung_noi_co_it_nhat_hai_nguon():
    from engine.bat_tu.di_biet_sach import DONG_DANG, moi_cau_trich
    assert DONG_DANG and all(len({c[0] for c in cau}) >= 2 for _, cau, *_ in DONG_DANG)
    nam, nu = ({d["y"] for d in cast_bat_tu(birth_datetime_local="1978-11-03T22:15", gender=g)["dong_dang_sach"]} for g in ("nam", "nữ"))
    assert not any("lá của nữ" in y for y in nam) and not any("lá của nam" in y for y in nu) and len(nam) == len(nu)
    assert all(cau.strip() and isinstance(trang, int) and trang > 0 for _, cau, trang in moi_cau_trich())


# ─── Nhãn bốn trụ: theo tr. 149, không chia tuổi ───────────────

def test_nhan_bon_tru_theo_sach_khong_tu_dat_khoang_tuoi():
    """Bản cũ ghi «0-15 tuổi», «16-30 tuổi»… dưới mỗi trụ; sách (tr. 149) chỉ nói niên thiếu, trung niên, tuổi già."""
    from engine.bat_tu.constants import PILLAR_DOMAIN, PILLAR_DOMAIN_NGUON

    for vi_tri, nhan in PILLAR_DOMAIN.items():
        assert not any(ch.isdigit() for ch in nhan), (vi_tri, nhan)
    assert "tổ tiên" in PILLAR_DOMAIN["year"] and "niên thiếu" in PILLAR_DOMAIN["year"]
    assert "anh chị em" in PILLAR_DOMAIN["month"] and "cha mẹ" in PILLAR_DOMAIN["month"]
    assert "vợ, chồng" in PILLAR_DOMAIN["day"] and "con cái" in PILLAR_DOMAIN["hour"] and "tuổi già" in PILLAR_DOMAIN["hour"]
    assert PILLAR_DOMAIN_NGUON["trang"] == 149 and PILLAR_DOMAIN_NGUON["trang_phep_co"] == 454
    st = cast_bat_tu(birth_datetime_local="1990-03-15T08:20", gender="nữ")
    assert st["nguon_bon_tru"] == PILLAR_DOMAIN_NGUON
    assert st["tu_tru"]["pillars"]["year"]["domain_vi"] == PILLAR_DOMAIN["year"]


def test_suc_dung_than_ke_dung_dieu_co_tren_la():
    """Tr. 97, 382: chọn được dụng thần rồi còn phải xem nó có lực hay không. Mỗi điều kê ra phải đúng với bốn trụ."""
    from engine.bat_tu.constants import BRANCH_HIDDEN_STEMS, STEM_ELEMENT
    thau = goc = dung = 0
    for y in range(1950, 2010):
        st = cast_bat_tu(birth_datetime_local=f"{y}-{y % 12 + 1:02d}-{y % 27 + 1:02d}T{y % 24:02d}:20", gender="nam" if y % 2 else "nữ")
        p, s = st["tu_tru"]["pillars"], st["dung_than"]["suc"]
        h = st["dung_than"]["dung_than_element"]
        assert s["hanh"] == h
        assert s["thau"] == any(STEM_ELEMENT[p[k]["stem"]] == h for k in ("year", "month", "hour"))
        assert s["co_goc"] == any(STEM_ELEMENT[c] == h for k in p for c in BRANCH_HIDDEN_STEMS[p[k]["branch"]])
        assert 0 <= s["phan_tram"] <= 100 and [c["trang"] for c in s["loi_sach"]] == [97, 382, 97]
        thau, goc, dung = thau + s["thau"], goc + s["co_goc"], dung + bool(s["bi_dung"])
    assert 10 < thau < 50 and goc > 40 and 10 < dung < 50           # lá khác nhau thì lời phải khác nhau


def test_hai_the_hay_bi_che_chi_ke_khi_hai_sach_khac_nhau():
    """«Trích Thiên Tủy» tr. 78 và 85 đặt điều kiện cho hai thế mà sách làm chuẩn chê thẳng (tr. 89–90)."""
    from engine.bat_tu.thap_than import thap_than_of
    r = random.Random(20261224)
    dem = Counter()
    for _ in range(700):
        st = cast_bat_tu(birth_datetime_local=f"{r.randint(1940, 2015)}-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}T{r.randint(0, 23):02d}:30",
                         gender=r.choice(("nam", "nữ")))
        p = st["tu_tru"]["pillars"]
        lo = {thap_than_of(p["day"]["stem"], p[k]["stem"]) for k in ("year", "month", "hour")}
        ma = {d["ma"] for d in st["di_biet_sach"]}
        assert ("thuong_quan_gap_quan" in ma) == ({"Thương Quan", "Chính Quan"} <= lo and bool(lo & {"Chính Tài", "Thiên Tài"}))
        vuong = st["dung_than"]["truong_hop"]["than"] == "vuong"
        if {"Chính Quan", "Thất Sát"} <= lo:
            assert ("quan_sat_hon_tap" in ma) == vuong
        else:
            assert "quan_sat_hon_tap" not in ma
        dem.update(ma & {"thuong_quan_gap_quan", "quan_sat_hon_tap"})
    assert 0 < dem["thuong_quan_gap_quan"] < 70 and 0 < dem["quan_sat_hon_tap"] < 70, dem
