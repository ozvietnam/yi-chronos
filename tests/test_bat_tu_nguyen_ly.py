"""Nguyên lý gốc của Tứ Trụ (ADR-0042): quy tắc sinh ra bảng, số đo in cho khách, và mục «Vì sao» của từng lá."""
from __future__ import annotations

import json
import random
from pathlib import Path

import pytest

from engine.bat_tu import cast_bat_tu, nguyen_ly
from engine.bat_tu.constants import BRANCH_HIDDEN_STEMS, EARTHLY_BRANCHES, HEAVENLY_STEMS
from engine.bat_tu.dieu_hau_bang import BANG_DIEU_HAU
from engine.bat_tu.do_vuong import CAC_TRU
from engine.bat_tu.nguyen_ly_do import KHOANG, _la, do, doc_bo_do


def _ngau_nhien(so: int, hat: int = 11):
    rd = random.Random(hat)
    for _ in range(so):
        yield cast_bat_tu(gender=rd.choice(["nam", "nữ"]), birth_datetime_local=(
            f"{rd.randint(1930, 2030)}-{rd.randint(1, 12):02d}-{rd.randint(1, 28):02d}T{rd.randint(0, 22):02d}:30"))


# ── Quy tắc sinh ra bảng ─────────────────────────────────────────────────────

@pytest.mark.parametrize("chi", EARTHLY_BRANCHES)
def test_can_tang_sinh_lai_dung_bang(chi):
    sinh = [g["can"] for g in nguyen_ly.goc_can_tang(chi)]
    assert sorted(sinh) == sorted(BRANCH_HIDDEN_STEMS[chi])


def test_can_thang_do_can_nam_va_can_gio_do_can_ngay_theo_bai_ca_cua_sach():
    # Ngũ hổ độn: Giáp Kỷ khởi Bính Dần, Ất Canh khởi Mậu Dần, Bính Tân khởi Canh Dần, Đinh Nhâm khởi Nhâm Dần, Mậu Quý khởi Giáp Dần.
    ho = dict(zip("Giáp Kỷ Ất Canh Bính Tân Đinh Nhâm Mậu Quý".split(), "Bính Bính Mậu Mậu Canh Canh Nhâm Nhâm Giáp Giáp".split()))
    # Ngũ thử độn: Giáp Kỷ khởi Giáp Tý, Ất Canh khởi Bính Tý, Bính Tân khởi Mậu Tý, Đinh Nhâm khởi Canh Tý, Mậu Quý khởi Nhâm Tý.
    thu = dict(zip("Giáp Kỷ Ất Canh Bính Tân Đinh Nhâm Mậu Quý".split(), "Giáp Giáp Bính Bính Mậu Mậu Canh Canh Nhâm Nhâm".split()))
    for can in HEAVENLY_STEMS:
        assert nguyen_ly.can_thang_tu_nam(can, "Dần") == ho[can]
        assert nguyen_ly.can_gio_tu_ngay(can, "Tý") == thu[can]


def test_quy_tac_can_thang_can_gio_khop_lich_that():
    for r in _ngau_nhien(150):
        p = r["tu_tru"]["pillars"]
        assert nguyen_ly.can_thang_tu_nam(p["year"]["stem"], p["month"]["branch"]) == p["month"]["stem"]
        assert nguyen_ly.can_gio_tu_ngay(p["day"]["stem"], p["hour"]["branch"]) == p["hour"]["stem"]


# ── Bộ đo và con số in cho khách ─────────────────────────────────────────────

def test_so_do_in_cho_khach_chay_lai_ra_dung_tung_so():
    assert do() == nguyen_ly.KET_QUA


def test_bo_do_chi_gom_la_hop_phep_can_chi():
    ds = doc_bo_do()
    assert len(ds) == 386 and {d[2] for d in ds} == {0, 1}
    for tru, moc, _tot, trich in ds:
        nam, thang, ngay, gio = (t.split() for t in tru.split(" | "))
        assert nguyen_ly.can_thang_tu_nam(nam[0], thang[1]) == thang[0], tru
        assert nguyen_ly.can_gio_tu_ngay(ngay[0], gio[1]) == gio[0], tru
        assert moc and trich


def test_mot_minh_le_can_bang_khong_giai_duoc_va_la_qua_vuong_thi_dao_chieu():
    k = nguyen_ly.KET_QUA
    dung, tong = k["chi_can_bang"]
    assert 0.45 < dung / tong < 0.55
    ti_le = lambda khoang, phe: k["theo_phe"][khoang][phe][0] / k["theo_phe"][khoang][phe][1]  # noqa: E731
    assert ti_le("60-80", "kia") > ti_le("60-80", "minh")
    assert ti_le("80-100", "minh") > ti_le("80-100", "kia")
    assert k["dao_chieu"]["ngau_nhien_vuot"] / k["dao_chieu"]["so_lan_xao"] < 0.01


@pytest.mark.parametrize("phe", [0, 19.9, 20, 39.9, 40, 59.9, 60, 79.9, 80, 100])
def test_khoang_do_cua_trang_trung_khoang_cua_phep_do(phe):
    a, b = next((a, b) for a, b in KHOANG if a <= phe < b)
    assert nguyen_ly.khoang_do(phe) == f"{a}-{min(b, 100)}"


def test_bang_dieu_hau_so_voi_cung_thong_bao_giam():
    o = json.loads((Path(nguyen_ly.__file__).parent / "dieu_hau_cung_thong.json").read_text(encoding="utf-8"))["o"]
    cap = [(BANG_DIEU_HAU[(k.split("|")[0], int(k.split("|")[1]))][0][0], v) for k, v in o.items()]
    rd, bua = random.Random(1), 0
    for _ in range(500):
        xao = [v for _c, v in cap]
        rd.shuffle(xao)
        bua += sum(c in v for (c, _v), v in zip(cap, xao))
    assert nguyen_ly.DIEU_HAU_TRUNG == {"so_o": len(cap), "trung": sum(c in v for c, v in cap), "ghep_bua": round(bua / 500)}


# ── Mục «Vì sao» của từng lá ─────────────────────────────────────────────────

def _the(r):
    return next(b for b in r["nguyen_ly"]["buoc"] if b["ma"] == "the_cua_la")


def test_moi_buoc_co_bac_va_buoc_theo_sach_thi_co_cau_nguyen_van():
    for r in _ngau_nhien(40):
        buoc = r["nguyen_ly"]["buoc"]
        assert [b["ma"] for b in buoc] == ["the_cua_la", "khi_mua", "vi_sao_ngay", "nam_quan_he", "can_tang", "tien_de"]
        for b in buoc:
            assert b["bac"] in ("sach", "do", "suy", "gia_dinh") and b["loi"]
            if b["bac"] in ("sach", "suy"):
                assert b["trich"]
            for t in b["trich"]:
                assert t["nghia"] and t["nguon"]


def test_muc_vi_sao_khac_nhau_giua_cac_la():
    assert len({str(r["nguyen_ly"]["buoc"]) for r in _ngau_nhien(60)}) == 60


def test_the_cua_la_theo_dung_do_vuong():
    dem = {}
    for r in _ngau_nhien(400):
        phe = r["ngu_hanh"]["day_master_assessment"]["do_vuong"]["ty_le_phe_minh"]
        the = _the(r)["the"]
        assert the == ("thuan" if phe >= 80 else "can" if phe >= 40 else "chua_ro")
        dem[the] = dem.get(the, 0) + 1
        assert [h["la_nay"] for h in _the(r)["hinh"]].index(True) == min(int(phe // 20), 4)
    assert set(dem) == {"thuan", "can", "chua_ro"}
    assert dem["thuan"] < 60                      # lá quá mạnh là số ít


def test_la_qua_manh_ma_dung_than_la_hanh_ghim_thi_noi_ro_hai_nha_nguoc_nhau():
    co = 0
    for r in _ngau_nhien(600, hat=3):
        b = _the(r)
        ghim = {m["hanh"] for x in r["nguyen_ly"]["buoc"] if x["ma"] == "nam_quan_he" for m in x["muc"] if m["than"] in ("tài", "quan sát")}
        nguoc = b["the"] == "thuan" and r["dung_than"]["dung_than_element"] in ghim
        assert bool(b["khac_dung_than"]) == nguoc
        co += nguoc
    assert co


def test_vi_du_can_ly_doi_chieu_voi_sach():
    # «Trích Thiên Tủy Xiển Vi», chương Tri mệnh: Quý Dậu, Giáp Tý, Quý Hợi, Tân Dậu. Sách: 金水旺極, chuyên lấy vận kim thủy, không lấy hỏa thổ.
    phe, nhat_chu = _la("Quý Dậu | Giáp Tý | Quý Hợi | Tân Dậu")
    assert nhat_chu == "thủy" and phe >= nguyen_ly.MOC_QUA_VUONG


def test_loi_khong_doan_so_phan():
    cam = ("sẽ giàu", "sẽ nghèo", "chắc chắn", "số anh", "số chị", "định mệnh")
    for r in _ngau_nhien(30):
        chu = str(r["nguyen_ly"]).lower()
        assert not [c for c in cam if c in chu]
        assert all(k in r["tu_tru"]["pillars"] for k in CAC_TRU)
