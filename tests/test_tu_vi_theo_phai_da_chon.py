"""Đợt 2 dọn Tử Vi (ADR-0025): phái Tứ Hóa khách chọn phải tới mọi bài đọc; cách cục nào cũng có trang sách và có lá đủ điều kiện;
lời về Hóa Kỵ xét chỗ sao đứng."""
from __future__ import annotations

import asyncio
import datetime as dt

import pytest

from engine.tu_vi import cach_cuc_named as N
from engine.tu_vi import hoa_ky
from engine.tu_vi.from_birth import cast_la_so_from_birth
from engine.tu_vi.la_so_input_builder import build_la_so_input

CANH = "1990-08-14T10:30"      # năm Canh: các sách chép Tứ Hóa khác nhau


def _phai_khac():
    from engine.tu_vi.tu_hoa_phai import MAC_DINH, PHAI, bang_tu_hoa
    return next(p for p in PHAI if p != MAC_DINH and bang_tu_hoa(p)["Canh"] != bang_tu_hoa()["Canh"])


def _cong(monkeypatch, phai):
    """la_so_input mà cổng trang luận đưa cho máy viết (không chạm kho sách)."""
    from api import tu_vi_3layer as T
    import engine.atomization.output_filler_v2 as O
    nhan = {}

    class _Dung(Exception):
        pass

    def bat(i, *a, **k):
        nhan.update(i)
        raise _Dung
    monkeypatch.setattr(O, "render_3_layer", bat)
    if hasattr(T, "render_3_layer"):
        monkeypatch.setattr(T, "render_3_layer", bat)
    b = T._chi_ngay_sinh(T.ChuDeBirthInput(birth_datetime_local=CANH, gender="nam", chu_de="su_nghiep", tu_hoa_phai=phai))
    try:
        asyncio.run(T.render_from_birth(b))
    except Exception:
        pass
    assert nhan, "cổng chưa gọi tới máy viết"
    return nhan


def test_doi_phai_thi_trang_luan_doi_theo(monkeypatch):
    goc, khac = _cong(monkeypatch, None), _cong(monkeypatch, _phai_khac())
    assert goc["tu_hoa"] != khac["tu_hoa"]
    assert goc["chinh_tinh_per_palace"] == khac["chinh_tinh_per_palace"], "đổi phái Tứ Hóa không được làm dời sao"


def test_ma_phai_la_thi_bao_loi():
    from pydantic import ValidationError
    from api.tu_vi_3layer import BirthInput
    with pytest.raises(ValidationError):
        BirthInput(birth_datetime_local=CANH, tu_hoa_phai="khong_co")


def test_doi_phai_thi_chan_dung_doi_theo():
    from engine.chan_dung import build_chan_dung
    nguoi = {"birth_datetime_local": CANH, "gender": "nam"}
    assert build_chan_dung(nguoi)["menh"]["tu_hoa"] != build_chan_dung(nguoi, _phai_khac())["menh"]["tu_hoa"]


def test_khoa_nho_dem_phan_biet_ca_phu_tinh_va_phai():
    """Khoá cũ chỉ có chính tinh: sinh lệch sáu tháng, sáu giờ thì Mệnh, Thân trùng nhau, hai người nhận chung một bài."""
    from engine.atomization import narrative_gen as G
    from engine.tu_vi.an_sao import cast_la_so
    def lap(thang, gio, **k):
        la = cast_la_so(lunar_month=thang, lunar_day=9, hour_branch=gio, year_stem="Canh", year_branch="Ngọ", gender="nam", **k)
        return build_la_so_input(la, "nam", age_mu=37)
    a, b, c = lap(3, "Tý"), lap(9, "Ngọ"), lap(3, "Tý", tu_hoa_phai=_phai_khac())
    assert a["chinh_tinh_per_palace"] == b["chinh_tinh_per_palace"] and a["menh_palace"] == b["menh_palace"]
    khoa = [lambda i: G._chu_de_cache_key(i, "su_nghiep"), lambda i: G._chu_de_sau_cache_key(i, "su_nghiep"), G._laso_cache_key]
    for k in khoa:
        assert len({k(a), k(b), k(c)}) == 3 and k(a) == k(lap(3, "Tý"))


# ── cách cục có tên ──
def _la(ngay, gioi):
    return build_la_so_input(cast_la_so_from_birth(birth_datetime_local=ngay, gender=gioi), gioi)


def test_cach_nao_cung_co_trang_sach():
    for c in N.load_named_cach_cucs():
        assert c["slug"] in N.THEO_SACH or "trang" in c.get("nguon", ""), f"{c['slug']} chưa có nguồn"
        if c["slug"] not in N.THEO_SACH and not c.get("match_rule") and c["slug"] not in N.THEO_KHOP_LA:
            assert c.get("di_biet"), f"{c['slug']} không báo trên lá thì phải nói vì sao"


def test_dieu_kien_la_thi_bao_loi_chu_khong_im():
    with pytest.raises(ValueError):
        N._eval_condition({"type": "chua_viet"}, {"all_stars": {}})


# Mỗi cách một ngày sinh thật đủ điều kiện (dò bằng máy 2026-12-23). Cách nào không lá nào có được thì điều kiện đã chép sai.
VI_DU = {
    "am_duong_chieu_hu_vo": ("1951-09-25T06:40", "nữ"),
    "chien_ma": ("1973-03-21T15:30", "nữ"),
    "chiet_tuc_ma": ("1987-02-22T05:40", "nam"),
    "hinh_ky_giap_an": ("2009-03-02T02:40", "nữ"),
    "ho_cu_ho_vi": ("1966-08-21T12:20", "nữ"),
    "hoa_khong_kim_khong": ("1969-09-03T22:50", "nữ"),
    "kho_lo": ("1964-07-13T08:00", "nữ"),
    "kho_trong": ("2009-03-02T02:40", "nữ"),
    "ma_cung_do": ("1955-04-12T01:00", "nữ"),
    "mo_trung_thai_toa": ("1969-09-03T22:50", "nữ"),
    "phu_thi_ma": ("1999-10-12T09:40", "nam"),
    "tai_am_giap_an": ("2001-10-06T18:00", "nam"),
    "tai_da_co_quan": ("2009-03-02T02:40", "nữ"),
    "tam_hoa_lien_chau": ("1965-08-11T05:30", "nam"),
    "thien_khuyet": ("1975-06-18T23:40", "nữ"),
    "thu_hung_ma": ("1977-10-02T20:50", "nữ"),
    "toai_quan_luong_pha": ("2004-09-03T22:40", "nữ"),
    "tu_linh": ("1987-02-22T05:40", "nam"),
    "tuan_ma": ("1979-08-30T06:20", "nữ"),
    "vcd_dac_khong": ("1951-09-25T06:40", "nữ"),
}


def test_cach_nao_cung_co_la_du_dieu_kien():
    con = {c["slug"] for c in N.load_named_cach_cucs() if c.get("match_rule") and c["slug"] not in N.THEO_SACH}
    assert con == set(VI_DU)
    for slug, (ngay, gioi) in VI_DU.items():
        assert slug in {c["slug"] for c in N.match_named_cach_cucs(_la(ngay, gioi), [])}, slug


def test_cach_cua_thien_ma_theo_dung_sao_trong_sach():
    """Tân Biên phần 2 trang 12: ngựa què là gặp Đà La, ngựa cùng đường là gặp Tuyệt. Máy cũ lấy Tuyệt cho ngựa què."""
    luat = {c["slug"]: str(c["match_rule"]) for c in N.load_named_cach_cucs()}
    assert "da_la" in luat["chiet_tuc_ma"] and "ts_tuyet" not in luat["chiet_tuc_ma"] and "ts_tuyet" in luat["ma_cung_do"]
    assert "long_tri" in luat["tu_linh"] and "thanh_long" not in luat["tu_linh"]
    assert "tam_thai" in luat["mo_trung_thai_toa"] and "ts_thai" not in luat["mo_trung_thai_toa"]


# ── Hóa Kỵ ──
def test_hoa_ky_xet_cho_dung():
    assert hoa_ky.o_la_goc("Thái Dương", "Ngọ")["nhe"] and hoa_ky.o_la_goc("Thái Âm", "Hợi")["nhe"]
    assert not hoa_ky.o_la_goc("Thái Dương", "Tý")["nhe"] and not hoa_ky.o_la_goc("Thái Âm", "Tỵ")["nhe"]
    assert hoa_ky.o_la_goc("Cự Môn", "Tý") is None, "sách không nêu đích danh thì không tự suy"
    assert hoa_ky.o_la_goc("Liêm Trinh", "Hợi", "Thủy")["nhe"] and hoa_ky.o_la_goc("Liêm Trinh", "Hợi", "Hỏa") is None


def test_hoa_ky_tren_la_that_noi_hai_kieu():
    """Người năm Giáp (Thái Dương hóa Kỵ): cùng một Hóa Kỵ, chỗ sáng và chỗ tối phải ra hai lời."""
    from engine.tu_vi.highlights import quet_diem_noi_bat
    from engine.tu_vi.an_sao import BRANCHES_TVI, cast_la_so
    loi = set()
    for thang in range(1, 13):
        for ngay in range(1, 31, 2):
            for gio in BRANCHES_TVI:
                la = build_la_so_input(cast_la_so(lunar_month=thang, lunar_day=ngay, hour_branch=gio, year_stem="Giáp", year_branch="Tý", gender="nam"), "nam", age_mu=40)
                loi |= {x["mo_ta"].split(". ")[1][:40] for x in quet_diem_noi_bat(la, {"lop_3_sach_co": {}}, 20) if x["mo_ta"].startswith("Hóa Kỵ")}
    assert any("nhưng đứng ở" in x for x in loi) and any("lại đứng ở" in x for x in loi)
