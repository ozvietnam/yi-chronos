"""ADR-0030: lời «Toàn Thư» quyển 3 (dịch từ chữ Hán) cho mười một cung ngoài Mệnh, chỉ khi lá đúng thế sách nêu."""
import json
import random
import re
from pathlib import Path

import pytest

from engine.tinh_hoa.dong_dang import Y as Y_DONG_DANG, _goc_phai
from engine.tu_vi import toan_thu_q3 as T
from engine.tu_vi.from_birth import cast_la_so_from_birth, tuoi_mu
from engine.tu_vi.khop_la import _CHINH
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.nguyet_do import La, doc_dieu_kien

BANG = json.loads(T.TEP.read_text(encoding="utf-8"))["y"]


def _la(sinh: str, gioi: str) -> dict:
    ls = cast_la_so_from_birth(birth_datetime_local=sinh, gender=gioi)
    return build_la_so_input(ls, gioi, birth_year=int(sinh[:4]), age_mu=tuoi_mu(sinh, "2026-06-01T12:00"))


@pytest.fixture(scope="module")
def nhieu_la():
    rd = random.Random(30)
    return [_la(f"{rd.randint(1950, 2012)}-{rd.randint(1, 12):02}-{rd.randint(1, 28):02}T{rd.randint(0, 22):02}:30", g)
            for g in ("nam", "nữ") for _ in range(40)]


def test_bang_du_va_dieu_kien_doc_duoc():
    assert len(BANG) > 1000 and len({d["ma"] for d in BANG}) == len(BANG)
    assert min(d["ma"] for d in BANG) > 464              # không trùng số với bảng quyển 2
    assert {d["cung"] for d in BANG} == set(T.DONG) and "menh" not in T.DONG
    for d in BANG:
        doc_dieu_kien(d["khi"])
        assert d["han"].strip() and d["viet"].strip() and 127 <= d["trang"] <= 148, d
        assert not re.search(r"[一-鿿]", d["viet"]), d
        if "chi:" in d["khi"] and d.get("cho"):
            assert d["cho"] in ("sang", "toi")


def test_du_muoi_bon_chinh_tinh_o_moi_cung():
    """Chỗ thiếu là chỗ SÁCH thiếu (bản in rơi mất đoạn), không phải máy bỏ sót: ghi rõ ra đây."""
    sach_thieu = {"tai_bach": {"that_sat"}, "tat_ach": {"tham_lang", "thien_luong"}, "dien_trach": {"that_sat"}}
    for cung in T.DONG:
        assert _CHINH - {d["sao"] for d in BANG if d["cung"] == cung} == sach_thieu.get(cung, set()), cung


def test_chu_han_co_that_trong_sach():
    trang = json.loads((Path(__file__).parent / "fixtures/toan_thu_q3_chu_han.json").read_text(encoding="utf-8"))["trang"]
    for d in BANG:
        gan = "".join(trang.get(str(d["trang"] + k), "") for k in (-1, 0, 1))
        if not d.get("ghi"):
            assert d["han"] in gan, d
        else:
            assert "bản" in d["ghi"], d               # chỗ chữa theo bản in khác phải nói rõ


def test_y_xep_tay_deu_co_that():
    """Câu trong bảng xếp tay phải có thật trong sách đúng cung ấy, và ý phải có tên trong bảng 'các sách gặp nhau'."""
    co = {(d["cung"], d["viet"]) for d in BANG}
    for cung, bang in T.DONG.items():
        for y, cac in bang.items():
            assert y in {a for a, _ in Y_DONG_DANG[cung]}, (cung, y)
            for v in cac:
                assert (cung, v) in co, (cung, v)


def test_moi_la_moi_khac(nhieu_la):
    for cung in T.DONG:
        bo = {tuple(y["nguyen_van"] for _, y in T.y_cung(La(v), cung)) for v in nhieu_la}
        assert len(bo) > 0.35 * len(nhieu_la), (cung, len(bo))     # máy trả giống nhau cho mọi lá là máy không đọc gì


def test_chi_noi_ve_sao_dang_o_cung_ay(nhieu_la):
    for v in nhieu_la:
        la = La(v)
        truoc = [set(x) for x in la.cho]
        for cung in T.DONG:
            i = la.cung[cung]
            assert all(s in la.cho[i] for s, _ in T.y_cung(la, cung))
            muon = T.y_cung(la, cung, muon=True)
            assert not (muon and la.cho[i] & _CHINH)
            assert all(s in la.cho[(i + 6) % 12] & _CHINH for s, _ in muon)
        assert [set(x) for x in la.cho] == truoc                   # mượn sao xong phải trả lại


def test_di_cung_sao_khac_thi_thay_cau_chung():
    """Trang 127: Thiên Cơ ở Huynh Đệ, đi cùng Thái Âm thì hai, ba người; câu chung về Thiên Cơ nhường chỗ."""
    ds = [d for d in BANG if d["cung"] == "huynh_de" and d["sao"] == "thien_co"]
    chung = {d["viet"] for d in ds if not d["khi"]}
    thay = 0
    rd = random.Random(5)
    for _ in range(400):
        la = La(_la(f"{rd.randint(1950, 2012)}-{rd.randint(1, 12):02}-{rd.randint(1, 28):02}T{rd.randint(0, 22):02}:30", "nam"))
        o = la.cho[la.cung["huynh_de"]]
        if not {"thien_co", "thai_am"} <= o:
            continue
        loi = next(y["source_quote"] for s, y in T.y_cung(la, "huynh_de") if s == "thien_co")
        assert loi.startswith("Đi cùng Thái Âm") and not any(c in loi.split(". ") for c in chung)
        thay += 1
    assert thay


def test_nam_nu_va_loi_nang(nhieu_la):
    """Lời nặng vẫn giữ (sách ghi thì giữ) nhưng đứng riêng, không lẫn vào câu thường."""
    nang = {d["viet"] for d in BANG if d.get("nang")}
    assert len(nang) > 10
    for v in nhieu_la:
        for cung in T.DONG:
            for _, y in T.y_cung(La(v), cung):
                assert y["vi_rieng"] in ("", "benh_nang", "loi_che")
                assert y["source_quote"] and y["page_start"]


def test_cac_ban_dich_toan_thu_tinh_mot_sach():
    assert _goc_phai("Toàn Thư (dịch từ chữ Hán), quyển 3, trang 129") == _goc_phai("Trần Đoàn (Vũ Tài Lục), trang 72") == _goc_phai("Toàn Thư (bản phiên âm, chưa soát chữ Hán), trang 150")
