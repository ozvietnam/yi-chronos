"""ADR-0019: chỗ các sách gặp nhau, chỗ nói khác; và bộ Nguyệt Đồ chỉ nói về đúng lá đang đọc.

Không cần wiki.sqlite3 (không có trên CI): dùng hai bảng nằm trong kho mã và lá số tính thật.
"""
from __future__ import annotations

import json
import re
from collections import Counter

import pytest

from engine.tinh_hoa import dong_dang
from engine.tinh_hoa.dong_dang import Y, gom
from engine.tinh_hoa.loi_de import de_doc
from engine.tu_vi import nguyet_do

LA = {"vi_tri": {"thien_dong": 3, "loc_ton": 3, "tu_vi": 0, "pha_quan": 0, "hoa_tinh": 7}, "menh": 3, "gioi": "M", "can": "giap", "chi": "ty",
      "tu_hoa": {"hoa_ky": "thai_duong"}, "sao_nho": {}}


def _c(i, loi, nguon, sao="Thiên Đồng", **them):
    return {"atom_id": i, "loi": loi, "nguon": [nguon], "sao": sao, "chua_chac": "", "muon": False, "rieng": False, **them}


@pytest.fixture
def bang(monkeypatch):
    def dat(cung, /, **y_cau):
        b = {}
        for y, ds in y_cau.items():
            for x in ds:
                b.setdefault((cung, x), []).append((y, False))
        monkeypatch.setattr(dong_dang, "_bang", lambda: b)
        monkeypatch.setitem(dong_dang.Y, cung, [("hien", "cung"), ("cung", "hien"), ("lo", None)])
    return dat


def test_hai_phai_cung_noi_thi_neu_kem_phai_noi_khac(bang):
    bang("menh", hien=["Hiền.", "Tính hiền."], cung=["Cứng."], lo=["Hay lo."])
    ra = gom([_c(1, "Hiền. Hay lo.", "Trung Châu, trang 1"), _c(2, "Tính hiền.", "Hàm Số, trang 2"), _c(3, "Cứng.", "Nguyệt Đồ, video số 3")], "menh", LA, "mao")
    assert len(ra) == 1      # "lo" chỉ một phái nói thì không gọi là gặp nhau
    assert ra[0]["y"] == "hien" and ra[0]["phai"] == ["Trung Châu", "Hàm Số"]
    assert ra[0]["khac"]["y"] == "cung" and ra[0]["khac"]["trich"][0]["nguon"] == "Nguyệt Đồ, video số 3"


def test_hai_ban_cua_cung_mot_sach_khong_tinh_la_hai(bang):
    bang("menh", hien=["Hiền."])
    assert not gom([_c(1, "Hiền.", "Trần Đoàn (Vũ Tài Lục), trang 1"), _c(2, "Hiền.", "Trần Đoàn, trang 9")], "menh", LA, "mao")


def test_cau_ngoai_bang_cau_chua_chac_cau_muon_sao_khong_tinh(bang):
    bang("menh", hien=["Hiền."])
    a = _c(1, "Hiền.", "Trung Châu, trang 1")
    for b in (_c(2, "Người hiền hậu.", "Hàm Số, trang 2"), _c(2, "Hiền.", "Hàm Số, trang 2", chua_chac="thiếu sao"), _c(2, "Hiền.", "Hàm Số, trang 2", muon=True)):
        assert not gom([a, b], "menh", LA, "mao")
    assert gom([a, _c(2, "Hiền.", "Hàm Số, trang 2")], "menh", LA, "mao")


@pytest.mark.parametrize("loi, sao, chi, duoc", [
    ("Thiên Đồng ở Mệnh thì hiền.", "Thiên Đồng", "mao", True),
    ("Gặp sao dữ. Thì hiền.", "Thiên Đồng", "mao", False),                          # điều kiện nằm ở câu đứng trước
    ("Thiên Đồng gặp Đà La thì buồn; nhưng hiền.", "Thiên Đồng", "mao", False),     # lá không có Đà La
    ("Thiên Đồng một mình thì hiền.", "Thiên Đồng", "mao", True),
    ("Phá Quân một mình thì hiền.", "Phá Quân", "ty", False),                       # Tử Vi đứng cùng
    ("Tham Lang: hiền.", "Thiên Đồng", "mao", False),                               # lời về sao không đứng ở đây
    ("Thiên Đồng sáng hay tối đều hiền.", "Thiên Đồng", "mao", False),
    ("Hỏa Tinh ở cùng cung thì hiền.", "Thiên Đồng", "mao", False),                 # Hỏa Tinh chỉ chiếu tới
    ("Gặp Hỏa Tinh thì hiền.", "Thiên Đồng", "mao", True),
])
def test_tung_menh_de_phai_dung_la(bang, loi, sao, chi, duoc):
    bang("menh", hien=[x for x, _ in dong_dang._doan(loi)] + ["Hiền."])
    ra = gom([_c(1, loi, "Trung Châu, trang 1", sao=sao), _c(2, "Hiền.", "Nguyệt Đồ, video số 2")], "menh", LA, chi)
    assert bool(ra) is duoc, ra


def test_bang_da_duyet_dung_khuon():
    d = json.loads(dong_dang.TEP.read_text(encoding="utf-8"))["cau"]
    y_co = {(c, y) for c, ds in Y.items() for y, _ in ds}
    assert len(d) > 700 and len({(x["cung"], x["y"], x["cau"]) for x in d}) == len(d)
    for x in d:
        assert (x["cung"], x["y"]) in y_co, x
        assert x["cau"] == x["cau"].strip() and len(dong_dang.TACH.split(x["cau"])) == 1, x   # đúng một mệnh đề, không thì không bao giờ trùng
        assert "⟪" not in x["cau"] and not re.search(r"(?<!\w)này thì(?!\w)", x["cau"].split(",")[0]), x
    for ds in Y.values():       # ý trái nhau phải khai hai chiều
        assert all((t, y) in ds for y, t in ds if t)


# ---- Nguyệt Đồ ----

@pytest.fixture(scope="module")
def cac_la():
    """Lá số dựng đúng đường máy chủ dựng, chỉ thay phần đọc kho bằng hàm rỗng."""
    import asyncio
    import random
    from datetime import datetime, timedelta

    from api import tu_vi_3layer as api
    r, ra = random.Random(19), []
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(api, "render_3_layer", lambda la_so: {})
        for _ in range(150):
            t = datetime(1955, 1, 1) + timedelta(minutes=r.randrange(55 * 525600))
            b = api.BirthInput(birth_datetime_local=t.strftime("%Y-%m-%dT%H:%M"), gender=r.choice(["nam", "nu"]))
            ra.append(nguyet_do.La(asyncio.run(api.render_from_birth(b))["la_so_input"]))
    return ra


def test_nguyet_do_moi_la_mot_khac(cac_la):
    bo = [frozenset((c, x["atom_id"], tuple(x["doan"])) for c in la.cung for x in nguyet_do.cau_cua_cung(c, la)) for la in cac_la]
    assert len(set(bo)) >= 145, len(set(bo))
    assert min(map(len, bo)) >= 10
    dem = Counter(x for b in bo for x in b)
    luon = {(d["id"], c) for d in nguyet_do._bang() for c in d["cung"] if d["khi"] == "luon"}
    qua_chung = [k for k, n in dem.items() if n > 0.9 * len(bo) and (k[1], k[0]) not in luon]
    assert not qua_chung, qua_chung


def test_nguyet_do_ten_sao_trong_bang_phai_co_that_tren_la(cac_la):
    """Gõ sai một tên sao thì điều kiện lặng lẽ không bao giờ đúng: mọi tên phải gặp ở ít nhất một lá thật."""
    co_that = set().union(*(o for la in cac_la for o in la.cho))
    for d in nguyet_do._bang():
        assert d["dk"] and d["trich"] and d["cung"], d
        for _, muc, ds in d["dk"]:
            if muc in ("co", "mot", "khong", "hoi", "hoimot", "khonghoi", "it2", "sang", "sangmot", "toi", "toimot", "hoisang"):
                assert set(ds) - {"*"} <= co_that, (d["id"], set(ds) - co_that)
        for x in d["trich"]:
            assert x.count("(") == x.count(")"), (d["id"], x)


def test_dau_doi_chieu_khong_hien_cho_khach():
    assert de_doc("Năng động, giỏi giao tiếp. ⟪Nguyên văn: ông ấy rất là năng động⟫") == "Năng động, giỏi giao tiếp."


def test_cho_trong_video_khong_goi_la_trang():
    from engine.tu_vi.provenance import cho_trong
    assert cho_trong("nguyet-do-so-menh-tiktok", 413) == "video số 413"
    assert cho_trong("tu-vi-ham-so", 12) == "trang 12"


def test_sao_duoc_neu_ten_thi_co_ten_viet_du_dau(cac_la):
    from engine.tu_vi.viet_names import STAR_VI
    can = {s for la in cac_la for c in la.cung for x in nguyet_do.cau_cua_cung(c, la) for s in x["sao"]}
    assert can and can <= set(STAR_VI), can - set(STAR_VI)


def test_cau_nguyet_do_noi_rieng_ve_nu_menh_khong_gan_cho_nam(bang):
    bang("menh", hien=["Hiền.", "Nữ mệnh là mẫu vợ hiền."])
    c = [_c(1, "Hiền.", "Trung Châu, trang 1"), _c(2, "Coi trọng tổ ấm. Nữ mệnh là mẫu vợ hiền.", "Nguyệt Đồ, video số 3")]
    assert not gom(c, "menh", LA, "mao")
    assert gom(c, "menh", {**LA, "gioi": "F"}, "mao")


def test_mot_menh_de_khong_dung_ca_hai_phia():
    trai = {(cung, y): k for cung, ds in Y.items() for y, k in ds}
    for (cung, cau), ys in dong_dang._bang().items():
        co = {y for y, _ in ys}
        assert not any(trai[cung, y] in co for y in co), (cung, cau)


@pytest.mark.parametrize("loi, nam, nu", [("Vợ đẹp.", True, False), ("Chồng là người giỏi.", False, True), ("Vợ chồng hòa thuận.", True, True), ("Hôn phối hiền.", True, True)])
def test_loi_ta_vo_khong_gan_cho_khach_nu_va_nguoc_lai(loi, nam, nu):
    assert dong_dang._dung_gioi(loi, "phu_the", {"gioi": "M"}) is nam
    assert dong_dang._dung_gioi(loi, "phu_the", {"gioi": "F"}) is nu


def test_doc_cung_va_dong_dang_khoa_noi_dung_nguoi_lon_cho_tre_em(bang, monkeypatch):
    from engine.tinh_hoa import doc_cung

    # Nhận diện tuổi mụ < 18 cả từ dai_van_hien_tai lẫn fallback birth_year=2025
    assert doc_cung._tuoi_tre_em({"dai_van_hien_tai": {"age_mu": 9}, "gender": "nam"}) == 9
    assert doc_cung._tuoi_tre_em({"dai_van_hien_tai": None, "birth_year": 2025, "gender": "nam"}) == 3
    assert doc_cung._tuoi_tre_em({"dai_van_hien_tai": {"age_mu": 18}, "gender": "nam"}) is None
    assert doc_cung._tuoi_tre_em({"dai_van_hien_tai": {"age_mu": float("inf")}, "gender": "nam"}) is None

    # Khóa đồng dạng khi tuoi_mu < 18 kể cả thiếu giới tính hoặc qua nhánh y_dong
    bang("menh")
    monkeypatch.setitem(dong_dang.Y, "menh", [("người bạn đời khá giả", None), ("hiền hòa, nhân hậu", None)])
    cau_ydong = [
        _c(1, "Cấu trúc mệnh.", "Trung Châu, trang 1", y_dong=[("người bạn đời khá giả", "Lấy vợ giàu.")]),
        _c(2, "Cấu trúc mệnh.", "Hàm Số, trang 2", y_dong=[("người bạn đời khá giả", "Có chồng sang.")]),
        _c(3, "Cấu trúc mệnh.", "Trung Châu, trang 3", y_dong=[("hiền hòa, nhân hậu", "Tính hiền, yêu gia đình.")]),
        _c(4, "Cấu trúc mệnh.", "Hàm Số, trang 4", y_dong=[("hiền hòa, nhân hậu", "Sống chan hòa cùng bạn bè.")]),
    ]
    ra_tre = gom(cau_ydong, "menh", {**LA, "gioi": ""}, "mao", tuoi_mu=9)
    assert [x["y"] for x in ra_tre] == ["hiền hòa, nhân hậu"]
    ra_lon = gom(cau_ydong, "menh", {**LA, "gioi": "M"}, "mao", tuoi_mu=None)
    assert {x["y"] for x in ra_lon} == {"người bạn đời khá giả", "hiền hòa, nhân hậu"}

    # _gom_cau chặn cả khi nguyen_van sạch nhưng source_quote chứa từ người lớn, lẫn lam_chung & khac
    monkeypatch.setattr(doc_cung, "nhan", lambda *_a, **_k: "nguoi")
    monkeypatch.setattr(doc_cung, "nhan_loi", lambda _a: "Sách")
    monkeypatch.setattr(doc_cung, "co_benh_nang", lambda _s: False)
    cac = [
        ({"atom_id": 10, "nguyen_van": "Câu chữ cổ ngắn.", "source_quote": "Có vợ nhỏ, tình nhân lấn quyền vợ cả."}, "trung_chau", "thien_dong", False),
        ({"atom_id": 11, "book_corpus_id": doc_cung.PHIEN_AM, "source_quote": "Hôn nhân bất hòa, ngoại tình."}, "toan_thu_han", "thien_dong", False),
        ({"atom_id": 12, "vi_rieng": "loi_che", "source_quote": "Dễ tự sát hoặc thất tiết."}, "trung_chau", "thien_dong", False),
        ({"atom_id": 13, "source_quote": "Bé sáng dạ, thích đọc sách cùng cha mẹ."}, "trung_chau", "thien_dong", False),
    ]
    cau_ok, khac_ok, chung_ok = doc_cung._gom_cau(cac, "menh", gender="nam", tuoi_mu=9)
    assert [c["atom_id"] for c in cau_ok] == [13]
    assert khac_ok == []
    assert chung_ok == []


def test_doc_cung_va_dong_dang_khoa_age_mu_18_khi_tuoi_duong_16(bang, monkeypatch):
    """Trẻ sinh cuối năm có age_mu=18 nhưng tuoi_duong=16 vẫn bị khóa ở cả 12 cung lẫn đồng dạng."""
    from engine.tinh_hoa import doc_cung

    bang("menh")
    monkeypatch.setitem(dong_dang.Y, "menh", [("người bạn đời khá giả", None), ("hiền hòa, nhân hậu", None)])
    monkeypatch.setattr(doc_cung, "nhan", lambda *_a, **_k: "nguoi")
    monkeypatch.setattr(doc_cung, "nhan_loi", lambda _a: "Sách")
    monkeypatch.setattr(doc_cung, "co_benh_nang", lambda _s: False)
    monkeypatch.setattr(doc_cung, "luan_sao_cung", lambda *_a, **_k: {"schools": {}})
    monkeypatch.setattr(doc_cung, "khung", lambda _la: {})
    monkeypatch.setattr(doc_cung, "lay_hinh_tuong_sao", lambda _s: None)

    la_so_16 = {
        "gender": "M",
        "dai_van_hien_tai": {"age_mu": 18},
        "tuoi_duong": 16,
        "fn_to_chi": {"menh": "mao"},
        "chinh_tinh_per_palace": {"mao": ["thien_dong"]},
    }
    sach_bang = {
        "menh": [
            ("thien_dong", {
                "atom_id": 20, "source_quote": "Có vợ nhỏ, tình nhân lấn quyền vợ cả.",
                "phai": "trung_chau", "y_dong": [("người bạn đời khá giả", "Lấy vợ giàu.")],
            }),
            ("thien_dong", {
                "atom_id": 21, "source_quote": "Bé sáng dạ, thích đọc sách cùng cha mẹ.",
                "phai": "trung_chau", "y_dong": [("hiền hòa, nhân hậu", "Tính hiền, yêu gia đình.")],
            }),
            ("thien_dong", {
                "atom_id": 22, "source_quote": "Bé ham học hỏi và giúp đỡ bạn bè.",
                "phai": "ham_so", "y_dong": [("hiền hòa, nhân hậu", "Sống chan hòa cùng bạn bè.")],
            }),
            ("thien_dong", {
                "atom_id": 23, "source_quote": "Dễ kết hôn sớm.",
                "phai": "ham_so", "y_dong": [("người bạn đời khá giả", "Có chồng sang.")],
            }),
        ],
    }
    ket_qua = doc_cung.muoi_hai_cung({}, la_so_16, {**LA, "gioi": "M"}, sach_bang=sach_bang)
    o_menh = next(x for x in ket_qua if x["cung"] == "menh")
    assert {c["atom_id"] for c in o_menh["cau"]} == {21, 22}
    assert [x["y"] for x in o_menh["dong_dang"]] == ["hiền hòa, nhân hậu"]

    # Gọi trực tiếp gom với tuoi_mu=18, tuoi_duong=16 vẫn khóa (không cần giả mạo tuoi_mu=17)
    cau_ydong = [
        _c(1, "Cấu trúc mệnh.", "Trung Châu, trang 1", y_dong=[("người bạn đời khá giả", "Lấy vợ giàu.")]),
        _c(2, "Cấu trúc mệnh.", "Hàm Số, trang 2", y_dong=[("người bạn đời khá giả", "Có chồng sang.")]),
        _c(3, "Cấu trúc mệnh.", "Trung Châu, trang 3", y_dong=[("hiền hòa, nhân hậu", "Tính hiền, yêu gia đình.")]),
        _c(4, "Cấu trúc mệnh.", "Hàm Số, trang 4", y_dong=[("hiền hòa, nhân hậu", "Sống chan hòa cùng bạn bè.")]),
    ]
    assert [x["y"] for x in gom(cau_ydong, "menh", {**LA, "gioi": "M"}, "mao", tuoi_mu=18, tuoi_duong=16)] == [
        "hiền hòa, nhân hậu"
    ]
