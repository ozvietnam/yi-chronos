"""ADR-0038: «Trung Châu» quyển 1, mục "Tính chất các sao ở 12 cung": bảng ý rút gọn theo cung, sao, thế đứng."""
import json
import random
import re

import pytest

from engine.tinh_hoa.dong_dang import Y as Y_DONG_DANG
from engine.tu_vi import trung_chau_q1 as T
from engine.tu_vi.from_birth import cast_la_so_from_birth, tuoi_mu
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.nguyet_do import La, doc_dieu_kien

TAI = json.loads(T.TEP.read_text(encoding="utf-8"))
BANG = TAI["y"]


def _la(sinh: str, gioi: str) -> dict:
    ls = cast_la_so_from_birth(birth_datetime_local=sinh, gender=gioi)
    return build_la_so_input(ls, gioi, birth_year=int(sinh[:4]), age_mu=tuoi_mu(sinh, "2026-06-01T12:00"))


@pytest.fixture(scope="module")
def nhieu_la():
    rd = random.Random(38)
    return [_la(f"{rd.randint(1950, 2012)}-{rd.randint(1, 12):02}-{rd.randint(1, 28):02}T{rd.randint(0, 22):02}:30", g)
            for g in ("nam", "nữ") for _ in range(60)]


def test_du_muoi_hai_cung_va_doc_duoc():
    assert len(BANG) > 1100 and len({d["ma"] for d in BANG}) == len(BANG) and min(d["ma"] for d in BANG) > 70000
    assert {d["cung"] for d in BANG} == set(Y_DONG_DANG)
    for cung in Y_DONG_DANG:                            # cung nào cũng có lời cho đủ mười bốn sao chính
        assert len({d["sao"] for d in BANG if d["cung"] == cung}) >= 14, cung
    for d in BANG:
        assert 157 <= d["trang"] <= 394 and d["viet"].strip() and not re.search(r"[一-鿿$]", d["viet"] + d["khi"]), d
        assert set(d.get("dong", [])) <= {a for a, _ in Y_DONG_DANG[d["cung"]]}, d


def test_khong_chep_nguyen_van_sach_con_ban_quyen():
    """Kho mã để công khai. Bảng chỉ được giữ ý rút gọn: không có trường nguyên văn, không câu nào dài."""
    assert all(set(d) <= {"ma", "cung", "sao", "khi", "viet", "trang", "dong", "nang"} for d in BANG)
    assert max(len(d["viet"]) for d in BANG) < 130


def test_sao_doi_tinh_la_chinh_sao_ay(nhieu_la):
    """`hoa:cu_mon@ky` là Cự Môn mang Hóa Kỵ, không phải Cự Môn đứng cạnh một sao khác mang Hóa Kỵ."""
    dk, thay, khac = doc_dieu_kien("hoa:cu_mon@ky"), 0, 0
    for v in nhieu_la:
        la, i = La(v), None
        ky = next(h["star"] for h in v["tu_hoa"] if h["hoa"] == "hoa_ky")
        i = next(k for k in range(12) if "cu_mon" in la.cho[k])
        assert (la.dung(dk, i) is not None) == (ky == "cu_mon")
        thay, khac = thay + (ky == "cu_mon"), khac + (ky != "cu_mon")
    assert thay and khac


def test_moi_dong_deu_co_la_mang_the_ay():
    """Câu đòi một thế không lá nào có thì nằm chết mà không báo. Ở đây xét phần hai vòng sao chính (gồm cả độ sáng)."""
    from engine.tu_vi.khop_la import _CHINH
    from engine.tu_vi.nguyet_do import _do_sang
    tu = {"tu_vi": 0, "thien_co": 11, "thai_duong": 9, "vu_khuc": 8, "thien_dong": 7, "liem_trinh": 4}
    phu = {"thien_phu": 0, "thai_am": 1, "tham_lang": 2, "cu_mon": 3, "thien_tuong": 4, "thien_luong": 5, "that_sat": 6, "pha_quan": 10}
    vong = [{**{s: (t + k) % 12 for s, k in tu.items()}, **{s: (4 - t + k) % 12 for s, k in phu.items()}} for t in range(12)]
    CHI = ["ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi"]

    def duoc(v: dict, sao: str, dk: list) -> bool:
        i = v[sao]
        for noi, muc, ds in dk:
            if noi:
                continue
            xa = {"co": {0}, "mot": {0}, "hoi": {0, 4, 6, 8}, "hoimot": {0, 4, 6, 8}}.get(muc)
            if xa:
                cap = [s for s in ds if s in _CHINH]
                gap = [(v[s] - i) % 12 in xa for s in cap]
                if cap and not (all(gap) if muc in ("co", "hoi") else any(gap) or len(cap) < len(ds)):
                    return False
            elif muc == "khong" and any(v.get(s) == i for s in ds):
                return False
            elif muc == "chi" and CHI[i] not in ds:
                return False
            elif muc == "don" and sum(x == i for x in v.values()) != 1:
                return False
            elif muc in ("sang", "toi") and any(_do_sang(s, i) != muc for s in ds):
                return False
        return True

    hong = [d for ds in T._bang().values() for d in ds if d["sao"] in _CHINH and not any(duoc(v, d["sao"], d["dk"]) for v in vong)]
    assert not hong, hong
    assert all(k["ly_do"] for k in TAI["khong_the_co"])


def test_moi_la_moi_khac_va_noi_ro_la_loi_rut_gon(nhieu_la):
    bo, tong = set(), 0
    for v in nhieu_la:
        la = La(v)
        ds = [(c, s, y) for c in la.cung for s, y in T.y_cung(la, c)]
        assert all(s in la.cho[la.cung[c]] for c, s, _ in ds)
        assert all(not y["la_loi_sach"] and y["ghim"] == "rut_gon" and "quyển 1, trang tệp" in y["cho_trong"] for *_, y in ds)
        bo.add(tuple(y["source_quote"] for *_, y in ds))
        tong += len(ds)
    assert len(bo) == len(nhieu_la) and tong / len(nhieu_la) > 10


def test_vao_phan_muoi_hai_cung_va_nhan_noi_ro_quyen():
    from engine.atomization.output_filler_v2 import _them_sach_bang
    from engine.tu_vi.provenance import cho_trong
    ra = _them_sach_bang({}, _la("1990-08-17T09:10", "nữ"))
    assert any(y.get("phai") == "trung_chau" and y["atom_id"] <= -70001 for ds in ra.values() for _, y in ds)
    assert cho_trong("tam-hop-phai-quyen-1", 180) == "quyển 1, trang 180" and cho_trong("trung-chau-tu-vi-dau-so-2", 512) == "quyển 2, trang 512"


RIENG = [d for d in BANG if d["ma"] > 71125]


def test_cau_nhay_cam_duoc_giu_va_de_rieng():
    """CEO 24/12: "Đưa vào". Câu về cái chết, tự hại, chuyện chăn gối phải có mặt, và dòng nào cũng phải mang nhãn để màn hình đặt riêng kèm lời dẫn."""
    assert {d["nang"] for d in RIENG if "nang" in d} == {"benh_nang", "chuyen_rieng", "tu_hai", "loi_che"} and len(RIENG) >= 57
    nhay = re.compile(r"chăn gối|tình dục|ham muốn|sinh lý|chán sống|tự hại|mất sớm|mất trước|tính mạng|mất ở nơi xa")
    assert all(d.get("nang") for d in BANG if nhay.search(d["viet"]) and d["viet"] != "thích hưởng thụ; có Hỏa Tinh, Linh Tinh thì nhiều ham muốn vật chất")
    assert not any(d.get("dong") for d in RIENG)            # không kéo vào phần "các sách gặp nhau" đứng đầu trang


def test_cau_tu_hai_khong_ta_cach_lam():
    """Sách có câu tả cả cách tự hại. Bảng chỉ nói có câu ấy và điều tác giả ghi là chưa chắc, không nhắc cách."""
    ds = [d["viet"] for d in BANG if d.get("nang") == "tu_hai"]
    assert len(ds) == 2 and not any(re.search(r"sông|nước|dao|thuốc|treo|nhảy", x) for x in ds)


def test_cau_nhay_cam_nam_o_phan_gap_va_khong_toi_may_viet():
    from engine.atomization.output_filler_v2 import _them_sach_bang
    from engine.tinh_hoa.doc_cung import _gom_cau
    gap = set()
    rd = random.Random(7)
    for _ in range(150):
        v = _la(f"{rd.randint(1950, 2012)}-{rd.randint(1, 12):02}-{rd.randint(1, 28):02}T{rd.randint(0, 22):02}:30", rd.choice(("nam", "nữ")))
        o_may: dict = {c: {"cross_views": {s: {"schools": {}, "total_atoms": 0} for ds in v["chinh_tinh_per_palace"].values() for s in ds}, "phu_tinh_views": {}} for c in v["fn_to_chi"]}
        for cung, ds in _them_sach_bang(o_may, v).items():
            chinh, khac, _ = _gom_cau([(y, y.get("phai") or "toan_thu_han", s, False) for s, y in ds], cung)
            assert not [c for c in chinh if re.search(r"chăn gối|tình dục|chán sống|tự hại", c["loi"]) and c["atom_id"] <= -70001]
            gap |= {k["vi"] for k in khac}
        may = [a for o in o_may.values() for cv in o["cross_views"].values() for ds in cv["schools"].values() for a in ds]
        assert may and not [a for a in may if a["vi_rieng"]]
    assert {"chuyen_rieng", "benh_nang"} <= gap


def test_dieu_kien_o_cung_than():
    """"Tham Lang thủ Mệnh mà cung Thân có Thất Sát hoặc Phá Quân": xét ở cung Thân đóng, không phải ở cung Mệnh."""
    dk = doc_dieu_kien("than.mot:that_sat,pha_quan")
    thay = set()
    rd = random.Random(3)
    for _ in range(80):
        la = La(_la(f"{rd.randint(1950, 2012)}-{rd.randint(1, 12):02}-11T{rd.randint(0, 22):02}:30", "nam"))
        co = bool({"that_sat", "pha_quan"} & la.cho[la.than])
        assert (la.dung(dk, la.cung["menh"]) is not None) == co
        thay.add(co)
    assert thay == {True, False}
