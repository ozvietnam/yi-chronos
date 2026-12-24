"""ADR-0038: lời «Toàn Thư» quyển 1 (hỏi đáp từng sao), chép tay thành bảng điều kiện; lá đúng thế thì câu mới hiện."""
import json
import random
import re
import unicodedata
from pathlib import Path

import pytest

from engine.tinh_hoa.dong_dang import Y as Y_DONG_DANG
from engine.tu_vi import toan_thu_q1 as T
from engine.tu_vi.from_birth import cast_la_so_from_birth, tuoi_mu
from engine.tu_vi.khop_la import _CHINH
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.nguyet_do import La

TAI = json.loads(T.TEP.read_text(encoding="utf-8"))
BANG = TAI["y"]
TRANG = json.loads((Path(__file__).parent / "fixtures/toan_thu_q1_nguyen_van.json").read_text(encoding="utf-8"))["trang"]


def _gon(chu: str) -> str:
    return " ".join(re.sub(r"[\W_]+", " ", re.sub(r"<!--.*?-->", " ", unicodedata.normalize("NFC", chu))).split()).lower()


def _la(sinh: str, gioi: str) -> dict:
    ls = cast_la_so_from_birth(birth_datetime_local=sinh, gender=gioi)
    return build_la_so_input(ls, gioi, birth_year=int(sinh[:4]), age_mu=tuoi_mu(sinh, "2026-06-01T12:00"))


@pytest.fixture(scope="module")
def nhieu_la():
    rd = random.Random(38)
    return [_la(f"{rd.randint(1950, 2012)}-{rd.randint(1, 12):02}-{rd.randint(1, 28):02}T{rd.randint(0, 22):02}:30", g)
            for g in ("nam", "nữ") for _ in range(40)]


def test_doan_trich_dung_chu_trong_sach():
    assert len(BANG) > 280 and len({d["ma"] for d in BANG}) == len(BANG) and min(d["ma"] for d in BANG) > 60000
    for d in [*BANG, *({"trich": k["cau"], "trang": k["trang"]} for k in TAI["khong_the_co"])]:
        assert _gon(d["trich"]) in _gon(TRANG[str(d["trang"])] + " " + TRANG.get(str(d["trang"] + 1), "")), d


def test_dieu_kien_va_y_deu_doc_duoc():
    assert sum(len(ds) for ds in T._bang().values()) == len(BANG)      # điều kiện lạ thì doc_dieu_kien báo lỗi ngay khi nạp
    for d in BANG:
        assert d["viet"].strip() and not re.search(r"[一-鿿]", d["viet"]), d
        assert set(d.get("dong", [])) <= {a for a, _ in Y_DONG_DANG[d["cung"]]}, d


def test_khong_dong_nao_doi_the_khong_the_co():
    """Mười bốn sao chính nằm trên hai vòng cứng. Dòng nào đòi hai sao chính không bao giờ gặp nhau là chép sai điều kiện: câu nằm chết mà không báo."""
    tu = {"tu_vi": 0, "thien_co": 11, "thai_duong": 9, "vu_khuc": 8, "thien_dong": 7, "liem_trinh": 4}
    phu = {"thien_phu": 0, "thai_am": 1, "tham_lang": 2, "cu_mon": 3, "thien_tuong": 4, "thien_luong": 5, "that_sat": 6, "pha_quan": 10}
    vong = [{**{s: (t + k) % 12 for s, k in tu.items()}, **{s: (4 - t + k) % 12 for s, k in phu.items()}} for t in range(12)]
    for (_, sao), ds in T._bang().items():
        if sao not in _CHINH:
            continue
        for d in ds:
            for _, muc, kia in d["dk"]:
                xa = {"co": {0}, "mot": {0}, "hoi": {0, 4, 6, 8}, "hoimot": {0, 4, 6, 8}}.get(muc)
                cap = [s for s in kia if s in _CHINH]
                if not xa or not cap or (muc in ("mot", "hoimot") and len(cap) < len(kia)):
                    continue
                gap = (all if muc in ("co", "hoi") else any)
                assert any(gap((v[s] - v[sao]) % 12 in xa for s in cap) for v in vong), d


def test_moi_la_moi_khac_va_chi_noi_sao_dang_co(nhieu_la):
    bo, tong = set(), 0
    for v in nhieu_la:
        la = La(v)
        ds = [(c, s, y) for c in la.cung for s, y in T.y_cung(la, c)]
        assert all(s in la.cho[la.cung[c]] for c, s, _ in ds)
        assert all("quyển 1, trang in" in y["cho_trong"] and "Câu trong sách:" in y["nguyen_van"] for *_, y in ds)
        bo.add(tuple(y["source_quote"] for *_, y in ds))
        tong += len(ds)
    assert len(bo) > 0.95 * len(nhieu_la)
    assert tong / len(nhieu_la) > 5


def test_loi_nang_dung_rieng(nhieu_la):
    assert {d.get("nang", "") for d in BANG} == {"", "loi_che", "benh_nang"}
    nang = {d["viet"].lower() for d in BANG if d.get("nang")}
    for v in nhieu_la:
        la = La(v)
        for c in la.cung:
            for _, y in T.y_cung(la, c):
                assert y["vi_rieng"] or not any(n in y["source_quote"].lower() for n in nang)


def test_vao_toi_phan_muoi_hai_cung():
    from engine.atomization.output_filler_v2 import _them_sach_bang
    ra = _them_sach_bang({}, _la("1990-08-17T09:10", "nữ"))
    assert any("quyển 1" in (y.get("cho_trong") or "") for ds in ra.values() for _, y in ds)


def test_vi_sao_sach_nhac_toi_nam_sinh_thu_tren_quyen_1():
    """Lời giải "Lộc Tồn của can năm chiếu tới" tìm ra trên quyển 2. Thử trên danh sách của quyển 1, vốn không dùng để tìm ra nó:
    cặp (cung, năm) sách khen phải có Lộc chiếu nhiều hơn hẳn cặp sách không nhắc."""
    from engine.tu_vi.an_sao import loc_ton
    from engine.tu_vi.khop_la import IDX_TO_CHI
    from engine.tu_vi.nguyet_do import doc_dieu_kien
    from engine.tu_vi.viet_names import vi_can
    CAN = ("giap", "at", "binh", "dinh", "mau", "ky", "canh", "tan", "nham", "quy")
    khen, khong = set(), set()
    for ds in T._bang().values():
        for d in ds:
            dk = {m: g for _, m, g in doc_dieu_kien(d["khi"])}
            if "can" not in dk or "chi" not in dk or "không hợp" in d["trich"]:
                continue
            for chi in dk["chi"]:
                for can in CAN:
                    (khen if can in dk["can"] else khong).add((chi, can))
    khong -= khen
    chieu = lambda ds: sum((loc_ton(vi_can(can)) - IDX_TO_CHI.index(chi)) % 12 in (0, 4, 6, 8) for chi, can in ds) / len(ds)  # noqa: E731
    assert len(khen) >= 20 and chieu(khen) > 0.75 and chieu(khong) < 0.35


def test_cau_nam_sinh_cua_quyen_1_co_loi_vi_sao():
    """Sinh năm Tân, Thái Âm ở Mệnh tại Dậu: Lộc Tồn đứng ngay ở Dậu. Câu chê thì không được giải bằng sao lành."""
    from engine.tu_vi.khop_la import IDX_TO_CHI
    from engine.tu_vi.nguyet_do import La
    def y(can, sao, chi, them):
        la = La({"can": can, "fn_to_chi": {"menh": chi}})
        la.cho[IDX_TO_CHI.index(chi)].add(sao)
        for s, c in them.items():
            la.cho[IDX_TO_CHI.index(c)].add(s)
        return dict(T.y_cung(la, "menh"))[sao].get("vi_nam", "")
    assert y("tan", "thai_am", "dau", {"loc_ton": "dau"}) == "người sinh năm Tân có Lộc Tồn đứng ở Dậu, ngay ở cung này"
    assert "Kình Dương" in y("canh", "thien_dong", "dau", {"loc_ton": "than", "kinh_duong": "dau"})
    assert y("binh", "thai_am", "dau", {"loc_ton": "ti"}) == ""       # câu không nhắc năm Bính thì không có gì phải giải
