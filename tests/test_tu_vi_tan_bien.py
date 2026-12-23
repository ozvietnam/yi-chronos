"""ADR-0030: «Tử Vi Đẩu Số Tân Biên» phần II thành bảng điều kiện: chữ phải có trong trang sách, thế sao phải có thật."""
import json
import random
import re
from pathlib import Path

import pytest

from engine.tinh_hoa.dong_dang import Y as Y_DONG_DANG
from engine.tu_vi import tan_bien as T
from engine.tu_vi.cross_school import PHAI_THEO_THE, SCHOOL_NAMES
from engine.tu_vi.from_birth import cast_la_so_from_birth, tuoi_mu
from engine.tu_vi.khop_la import _CHINH
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.provenance import CORPUS_PROVENANCE

BANG = json.loads(T.TEP.read_text(encoding="utf-8"))["y"]
CHI = "ty suu dan mao thin ti ngo mui than dau tuat hoi".split()


def _la(sinh: str, gioi: str) -> dict:
    ls = cast_la_so_from_birth(birth_datetime_local=sinh, gender=gioi)
    return build_la_so_input(ls, gioi, birth_year=int(sinh[:4]), age_mu=tuoi_mu(sinh, "2026-06-01T12:00"))


@pytest.fixture(scope="module")
def nhieu_la():
    rd = random.Random(31)
    return [_la(f"{rd.randint(1950, 2012)}-{rd.randint(1, 12):02}-{rd.randint(1, 28):02}T{rd.randint(0, 22):02}:30", g)
            for g in ("nam", "nữ") for _ in range(40)]


def _khuon() -> list[dict[int, set]]:
    """Mười hai cách xếp 14 sao chính, dựng từ phép an sao (Tử Vi và Thiên Phủ đối nhau qua trục Dần Thân)."""
    ra = []
    for z in range(12):
        f, o = (4 - z) % 12, {i: set() for i in range(12)}
        for s, k in dict(tu_vi=z, thien_co=z - 1, thai_duong=z - 3, vu_khuc=z - 4, thien_dong=z - 5, liem_trinh=z - 8, thien_phu=f, thai_am=f + 1,
                         tham_lang=f + 2, cu_mon=f + 3, thien_tuong=f + 4, thien_luong=f + 5, that_sat=f + 6, pha_quan=f + 10).items():
            o[k % 12].add(s)
        ra.append(o)
    return ra


def test_bang_doc_duoc_va_khong_trung_so():
    assert len(BANG) > 700 and len({d["ma"] for d in BANG}) == len(BANG) and min(d["ma"] for d in BANG) > 20000
    assert len({d["cung"] for d in BANG}) == 11 and "menh" not in {d["cung"] for d in BANG}
    for d in BANG:
        doc_dieu_kien(d["khi"])
        assert 106 <= d["trang"] <= 214 and d.get("nang", "") in ("", "benh_nang", "loi_che") and len(d["loi"]) > 6, d
        assert not re.search(r"[^\x20-\x7eÀ-ỹ“”–]", d["loi"]), d          # vụn chữ lạ do máy đọc ảnh


def test_chu_co_trong_trang_sach():
    trang = {int(k): set(v.split()) for k, v in json.loads((Path(__file__).parent / "fixtures/tan_bien_chu_trang.json").read_text(encoding="utf-8")).items()}
    for d in BANG:
        tu = re.findall(r"\w+", d["loi"].lower().replace("ba mươi tuổi", "30"))
        co = trang[d.get("theo", d["trang"])] | trang[d.get("theo", d["trang"]) + 1]     # "nhận định theo Thái Dương a": lời nằm ở trang của Thái Dương
        assert sum(t in co for t in tu) >= 0.85 * len(tu), d


def test_the_sao_nao_cung_co_that():
    """Máy đọc ảnh hay lẫn Tý với Tỵ: câu nào nói một thế không lá nào có thì là chép sai."""
    khuon = _khuon()
    for d in BANG:
        if d["sao"] not in _CHINH:
            continue
        for _, muc, ds in (dk := doc_dieu_kien(d["khi"])):
            for c in ds if muc == "chi" else [None]:                    # từng cung một, không chỉ cả câu
                assert any(d["sao"] in o and (c is None or CHI[i] == c) and all(
                    len(o) == 1 if m == "don" else CHI[i] in x if m == "chi" else set(x) & _CHINH <= o if m == "co" else True for _, m, x in dk)
                    for k in khuon for i, o in k.items()), (d, c)


def test_moi_the_mot_loi():
    """Mỗi sao, mỗi thế ở một cung chỉ có một lời cho mỗi loại (thường, nặng, chê)."""
    thay = {}
    for d in BANG:
        if d["sao"] in _CHINH:
            khoa = (d["cung"], d["sao"], d["khi"], d.get("nang", ""))
            assert khoa not in thay, (d, thay.get(khoa))
            thay[khoa] = d


def test_y_dong_dang_co_ten():
    for d in BANG:
        assert set(d.get("dong", [])) <= {a for a, _ in Y_DONG_DANG[d["cung"]]}, d
    assert sum(bool(d.get("dong")) for d in BANG) > 0.7 * len(BANG)


def test_muon_cuoi_muon_khong_bi_doc_thanh_chia_ly():
    """"Muộn lập gia đình mới tránh được chia ly" là lời khuyên cưới muộn, không phải lời nói sẽ chia ly."""
    ds = [d for d in BANG if d["cung"] == "phu_the" and "tránh được chia ly" in d["loi"]]
    assert ds and all(d["dong"] == ["nên cưới muộn, hoặc duyên đến muộn"] for d in ds)


def test_moi_la_moi_khac_va_chi_noi_sao_dang_o_cung(nhieu_la):
    for cung in {d["cung"] for d in BANG}:
        bo = set()
        for v in nhieu_la:
            la = La(v)
            i, ds, muon = la.cung[cung], T.y_cung(la, cung), T.y_cung(la, cung, muon=True)
            assert all(s in la.cho[i] for s, _ in ds) and all(s in la.cho[(i + 6) % 12] & _CHINH for s, _ in muon)
            bo.add(tuple(y["source_quote"] for _, y in ds + muon))
        assert len(bo) > (0.15 if cung == "no_boc" else 0.35) * len(nhieu_la), (cung, len(bo))


def test_khai_bao_phai():
    assert T.PHAI in SCHOOL_NAMES and T.PHAI not in PHAI_THEO_THE            # đi bằng bảng điều kiện, không đi bằng thẻ
    assert CORPUS_PROVENANCE[T.CORPUS]["phai_code"] == T.PHAI


def test_toi_duoc_bai_doc(nhieu_la):
    from engine.atomization.output_filler_v2 import _them_sach_bang
    ra = _them_sach_bang({}, nhieu_la[0])
    assert {y.get("phai") for ds in ra.values() for _, y in ds} >= {"toan_thu_han", "tan_bien"}
