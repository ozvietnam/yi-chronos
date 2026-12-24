"""ADR-0029: lời «Toàn Thư» quyển 2 (dịch từ chữ Hán) vào cung Mệnh và vận 10 năm, chỉ khi lá đúng thế sách nêu."""
import json
import random
import re
import unicodedata
from pathlib import Path

import pytest

from engine.tu_vi import toan_thu_q2 as T
from engine.tu_vi.from_birth import cast_la_so_from_birth, tuoi_mu
from engine.tu_vi.khop_la import IDX_TO_CHI
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.nguyet_do import La, doc_dieu_kien

Y = json.loads(T.TEP.read_text(encoding="utf-8"))["y"]
MA_NU = {d["ma"] for d in Y if "gioi:F" in d["khi"]}
MA_NAM = {d["ma"] for d in Y if "gioi:M" in d["khi"]}


def _la(sinh: str, gioi: str) -> dict:
    ls = cast_la_so_from_birth(birth_datetime_local=sinh, gender=gioi)
    return build_la_so_input(ls, gioi, birth_year=int(sinh[:4]), age_mu=tuoi_mu(sinh, "2026-06-01T12:00"))


@pytest.fixture(scope="module")
def nhieu_la():
    rd = random.Random(26)
    return [(g, _la(f"{rd.randint(1950, 2012)}-{rd.randint(1, 12):02}-{rd.randint(1, 28):02}T{rd.randint(0, 22):02}:30", g))
            for g in ("nam", "nữ") for _ in range(40)]


def test_bang_du_va_dieu_kien_doc_duoc():
    assert len(Y) == 464 and len({d["ma"] for d in Y}) == 464
    assert {d["loai"] for d in Y} == {"menh", "han"}
    for d in Y:
        doc_dieu_kien(d["khi"])
        assert d["trich"] and all(t.strip() for t in d["trich"]), d
        assert 88 <= d["trang"] <= 126, d


def _gon(chu: str) -> str:
    return " ".join(re.sub(r"[\W_]+", " ", re.sub(r"<!--.*?-->", " ", unicodedata.normalize("NFC", chu))).split()).lower()


def test_trich_dung_chu_trong_sach():
    """Từng đoạn phải có nguyên chữ trong bản dịch, ở đúng trang đã ghi (câu có thể vắt sang trang sau)."""
    trang = json.loads((Path(__file__).parent / "fixtures/toan_thu_q2_nguyen_van.json").read_text(encoding="utf-8"))["trang"]
    tat = _gon(" ".join(trang[k] for k in sorted(trang, key=int)))
    for d in Y:
        for t in d["trich"]:
            assert _gon(t) in tat, (d["ma"], t)
        gan = _gon(" ".join(trang.get(str(d["trang"] + 16 + k), "") for k in (0, 1)))
        assert _gon(d["trich"][0])[:60] in gan, (d["ma"], d["trang"])


def test_moi_la_moi_khac_va_khong_lac_gioi(nhieu_la):
    bo = set()
    for gioi, vao in nhieu_la:
        ds = T.y_menh(La(vao))
        i = La(vao).cung["menh"]
        for sao, y in ds:
            assert sao in La(vao).cho[i]
            assert y["nguyen_van"] and y["source_quote"] and y["page_start"]
        bo.add(tuple(y["nguyen_van"] for _, y in ds))
    assert len(bo) > 0.8 * len(nhieu_la)      # máy trả giống nhau cho mọi lá là máy không đọc gì (ADR-0015)


@pytest.mark.parametrize("gioi, cam", [("nam", MA_NU), ("nữ", MA_NAM)])
def test_loi_cho_nam_nu_khong_lan(nhieu_la, gioi, cam):
    assert MA_NU and cam is not None
    bang = {d["ma"]: d for d in Y}
    for g, vao in nhieu_la:
        if g != gioi:
            continue
        la = La(vao)
        ra = " ".join(y["nguyen_van"] for _, y in T.y_menh(la))
        for ma in cam:
            d = bang[ma]
            assert d["loai"] == "han" or d["sao"] not in la.cho[la.cung["menh"]] or T._cau(d) not in ra, ma


def test_nam_sinh_va_cung_phai_dung():
    """Sách, trang 103: Thiên Tướng ở Tỵ, Hợi, người sinh năm Bính, Mậu, Nhâm được phúc. Năm khác thì câu ấy không hiện."""
    def co(vao):
        return any("Bính, Mậu, Nhâm" in y["nguyen_van"] for s, y in T.y_menh(La(vao)) if s == "thien_tuong")
    vao = _la("1988-06-05T23:30", "nam")         # Mậu Thìn, Mệnh Thiên Tướng ở Tỵ
    assert co(vao)
    assert not co({**vao, "can": "giap"})


def test_vi_sao_sach_nhac_toi_nam_sinh():
    """ADR-0032: phần lớn câu "người năm X ở cung Y" giải được bằng Lộc Tồn, Kình Dương của can năm. Đo trên mọi cặp năm và cung."""
    from engine.tu_vi.an_sao import kinh_duong, loc_ton
    from engine.tu_vi.toan_thu_q2 import _CHE_NAM, _cau, vi_nam
    from engine.tu_vi.viet_names import vi_can
    dem = {True: [0, 0], False: [0, 0]}
    for d in Y:
        dk = {m: g for _, m, g in doc_dieu_kien(d["khi"])}
        for can in dk.get("can", []):
            for chi in dk.get("chi", []):
                la = La({"can": can})
                la.cho[loc_ton(vi_can(can))].add("loc_ton")
                la.cho[kinh_duong(vi_can(can))].add("kinh_duong")
                v = vi_nam(_cau(d), d["sao"], la, IDX_TO_CHI.index(chi))
                che = bool(_CHE_NAM.search(_cau(d)))
                assert not v or ("Kình Dương" in v or "hóa Kỵ" in v) == che, (d["ma"], v)
                dem[che][0] += bool(v)
                dem[che][1] += 1
    assert dem[False][0] / dem[False][1] > 0.8 and dem[True][0] / dem[True][1] > 0.6


def test_loi_nang_giu_nhung_de_rieng():
    assert T._nang("Mệnh yếu, nên biết năm ấy xuống suối vàng.") == "benh_nang"
    assert T._nang("Ở đất hãm thì hạ tiện dâm đãng.") == "loi_che"
    assert T._nang("Tính ôn hòa, thông minh.") == ""
    assert T._nang("Kình Dương thủ hạn hãy suy xét kỹ.") == T._nang("Phá Quân vào hạn cần suy cho kỹ.") == ""      # không phải "kỹ" của kỹ nữ
    nang = [d for d in Y if T._nang(T._cau(d))]
    assert 20 < len(nang) < 200      # có giữ, và không phải tất cả


def test_van_chi_lay_sao_o_cung_van(nhieu_la):
    co = 0
    for _, vao in nhieu_la:
        la = La(vao)
        i = IDX_TO_CHI.index("ngo")
        ds = T.y_han(la, i)
        assert all(s in la.cho[i] for s, _ in ds)
        co += bool(ds)
    assert co > 0.7 * len(nhieu_la)


def test_vao_muoi_hai_cung_va_van(nhieu_la):
    """Đường khách đi thật: lời Toàn Thư tới ô của sao, lời nặng nằm ở mục riêng chứ không mất."""
    from engine.atomization import output_filler_v2 as O
    from engine.tu_vi.loi_han import cac_loi
    _, vao = nhieu_la[0]
    ds = T.y_menh(La(vao))
    o = {"cross_views": {s: {"schools": {}, "schools_present": [], "total_atoms": 0} for s, _ in ds}, "phu_tinh_views": {}}
    ra = O._them_sach_bang({"menh": o}, vao)
    q2 = [y["atom_id"] for _, y in ds]                      # quyển 1 (ADR-0038) đứng sau, cùng ô
    assert [y["atom_id"] for _, y in ra["menh"]][:len(q2)] == q2
    vao_o = [y for cv in o["cross_views"].values() for y in cv["schools"].get(T.PHAI, []) if y["atom_id"] in q2]
    assert len(vao_o) == sum(1 for _, y in ds if not y["vi_rieng"])
    van, i = {}, vao["fn_to_chi"]["quan_loc"]
    nang = O._van_theo_sach(van, vao, i)
    tat = cac_loi(La(vao), IDX_TO_CHI.index(i))
    assert len(nang) + sum(cv["total_atoms"] for cv in van.values()) == len(tat)


def test_cho_dich_lech_anh_sach_da_sua():
    """Trang 91 in 壬丙, bản dịch thừa "Mậu"; trang 102 in 乙辛, bản dịch thừa "Kỷ, Bính". Khách đọc chữ đúng, kho giữ nguyên."""
    bang = {d["ma"]: d for d in Y}
    for ma, dung, thua in ((389, "Nhâm, Bính thì", "Mậu"), (428, "Ất, Tân là", "Kỷ")):
        assert dung in T._cau(bang[ma]) and thua not in T._cau(bang[ma])
        assert thua in " ".join(bang[ma]["trich"])
    for d in Y:
        for dich in d.get("sua") or {}:
            assert any(dich in t for t in d["trich"]), d["ma"]
