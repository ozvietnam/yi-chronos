"""ADR-0020, ADR-0032: phần "vì sao" dẫn từ khí của sao và khung cứng của 14 sao. Không cần wiki.sqlite3."""
from __future__ import annotations

import json
import re

import pytest

from engine.tinh_hoa.dong_dang import Y, gom
from engine.tinh_hoa.goc_khi import TEP, VONG_CUNG, _dung_the, _lech, bang, bang_ten, khung, vi_sao
from engine.tu_vi.an_sao import place_14_chinh_tinh
from engine.tu_vi.khop_la import TEN_VN

LA = {"vi_tri": {"thien_tuong": 5, "loc_ton": 5, "pha_quan": 11, "vu_khuc": 11}, "menh": 5, "gioi": "M"}


def test_bang_dung_khuon():
    assert {TEN_VN[s] for s, v in bang().items() if not v.get("phu")} == set(bang_ten()) and len(bang_ten()) == 14
    assert sum(1 for v in bang().values() if v.get("phu")) == 18
    y_co = {(c, y) for c, ds in Y.items() for y, _ in ds}
    trai = {(c, y): t for c, ds in Y.items() for y, t in ds if t}
    for s, v in bang().items():
        assert v["khi"] and v["nghia"] and v["loi"] and 21 <= v["trang"] <= 44, s
        co = [(d["cung"], d["y"]) for d in v["dan"]]
        theo_the = {k: [d.get("dk") for d in v["dan"] if (d["cung"], d["y"]) == k] for k in co}
        assert all(len(ds) == 1 or (all(ds) and len(set(ds)) == len(ds)) for ds in theo_the.values()), s       # một ý dẫn nhiều lối: mỗi lối một thế khác nhau
        for d in v["dan"]:
            assert (d["cung"], d["y"]) in y_co, (s, d)
            nguoc = next((e for e in v["dan"] if (e["cung"], e["y"]) == (d["cung"], trai.get((d["cung"], d["y"])))), None)
            assert not nguoc or (d.get("dk") and nguoc.get("dk") and d["dk"] != nguoc["dk"]), (s, d)      # hai điều trái nhau: phải nói rõ mỗi điều thuộc thế nào
            assert bool(d.get("khi")) == bool(d.get("dk")), (s, d)
            if d["bac"] == "sach":
                lo_p, hi_p = (130, 145) if d.get("quyen", 1) == 3 else (21, 44)
                assert d.get("quyen", 1) in (1, 3) and "loi" in d and lo_p <= d["trang"] <= hi_p, (s, d)
            else:
                assert d["bac"] == "suy" and d["ly"] and "loi" not in d, (s, d)
            assert d.get("theo") in (None, "hanh", "dau") and (not d.get("theo") or v.get(d["theo"])), (s, d)
            assert not re.search(r"(?<!\w)(?:sẽ|chắc chắn|nhất định)(?!\w)", d.get("ly", "")), (s, d)       # lời của mình không đoán chắc


def test_noi_ro_dau_la_loi_sach_dau_la_suy_ra():
    a = vi_sao("Cự Môn", "phu_mau", "khó gần hoặc xa cha mẹ sớm")
    assert a["bac"] == "sach" and "ở Phụ Mẫu thì bị bỏ rơi" in a["loi"] and a["nguon"].endswith("trang 32")
    b = vi_sao("Phá Quân", "menh", "thích đổi mới, không chịu ngồi yên")
    assert b["bac"] == "suy" and "“hao”" in b["loi"] and "Sách gốc nói" not in b["loi"]


@pytest.mark.parametrize("sao, cung, y", [
    ("Tử Vi", "tu_tuc", "nghiêng về con trai"),       # nhiều sách nói, nhưng chưa dẫn được
    ("Sao Không Có", "menh", "sống lâu"),
    ("Cả cung Mệnh", "menh", "sống lâu"),
])
def test_khong_dan_duoc_thi_im(sao, cung, y):
    assert vi_sao(sao, cung, y) is None


def test_moi_y_deu_co_loi_dan_hoac_co_trong_so():
    """Kế hoạch đợt 5: ý nào cũng phải có lời dẫn, hoặc ghi rõ đã đọc mà chưa dẫn được."""
    so = json.loads(TEP.read_text(encoding="utf-8"))["khong_dan"]
    dan = {(s, d["cung"], d["y"]) for s, v in bang().items() for d in v["dan"]}
    ghi = {(x["sao"], x["cung"], x["y"]) for x in so["so"]}
    assert not dan & ghi and len(ghi) == len(so["so"]) and {x["vi"] for x in so["so"]} == set(so["vi"])
    co = {(c, y) for _, c, y in dan | ghi} | {tuple(x) for x in so["y_it_sach"]["y"]}
    assert co == {(c, y) for c, ds in Y.items() for y, _ in ds}


def test_loi_co_dieu_kien_chi_hien_khi_la_dung_the():
    y = "có nhà đất, được thừa hưởng hoặc tự mua"
    yen, du = {"vi_tri": {"thai_duong": 3}}, {"vi_tri": {"thai_duong": 3, "kinh_duong": 7}}
    assert vi_sao("Thái Dương", "dien_trach", y, yen, 3) and vi_sao("Thái Dương", "dien_trach", y, du, 3) is None
    a = "có chức quyền, được trọng"
    assert "lúc Thái Dương sáng" in vi_sao("Thái Dương", "quan_loc", a, yen, 3)["loi"]
    assert vi_sao("Thái Dương", "quan_loc", a, {"vi_tri": {"thai_duong": 0}}, 0) is None       # ở Tý mặt trời tối
    for s, v in bang().items():
        for d in v["dan"]:
            if d.get("dk"):
                _dung_the(d["dk"], s, 0, yen)       # điều kiện lạ thì báo lỗi, không im lặng


def test_goc_nam_o_cho_hai_sao_gap_nhau():
    """61 ý sách chỉ nói khi có sao đi cùng: lời dẫn nêu chữ của cả hai sao, và chỉ hiện trên lá có đúng cặp ấy (ADR-0038)."""
    y = "vợ chồng dễ cãi nhau"
    gap, xa = {"vi_tri": {"thai_duong": 2, "cu_mon": 2}}, {"vi_tri": {"thai_duong": 2, "cu_mon": 7}}
    a = vi_sao("Thái Dương", "phu_the", y, gap, 2)
    assert "“quý”" in a["loi"] and "gọi Cự Môn bằng chữ “ám”" in a["loi"] and a["bac"] == "suy" and "26 và 32" in a["nguon"]
    assert vi_sao("Thái Dương", "phu_the", y, xa, 2) is None
    # một ý hai lối: lối đầu không đúng thế thì xét lối sau
    m = "nên cưới muộn, hoặc duyên đến muộn"
    assert "Thiên Phủ" in vi_sao("Liêm Trinh", "phu_the", m, {"vi_tri": {"liem_trinh": 4, "thien_phu": 4}}, 4)["loi"]
    assert "Thất Sát" in vi_sao("Liêm Trinh", "phu_the", m, {"vi_tri": {"liem_trinh": 1, "that_sat": 1}}, 1)["loi"]
    assert vi_sao("Liêm Trinh", "phu_the", m, {"vi_tri": {"liem_trinh": 2}}, 2) is None
    # Hóa Lộc không nằm trong bảng vị trí sao: phải lấy chỗ của sao mang nó, nếu không thì lời dẫn im lặng mãi
    lap = {"vi_tri": {"thien_co": 0, "thai_am": 8}, "tu_hoa": {"hoa_loc": "thai_am"}}
    assert vi_sao("Thiên Cơ", "tai_bach", "dư dả, khá giả", lap, 0) and vi_sao("Thiên Cơ", "tai_bach", "dư dả, khá giả", {**lap, "tu_hoa": {"hoa_loc": "cu_mon"}}, 0) is None
    vong = [{s: i for s, i in place_14_chinh_tinh(k).items()} for k in range(12)]
    ma = {v: k for k, v in TEN_VN.items()}
    for s, v in bang().items():
        for d in v["dan"]:
            if d.get("cap"):
                assert d["cap"] in d["dk"] or "Phá Quân" in d["ly"], (s, d)
                if d["cap"] in {ma[t] for t in bang_ten()}:            # cặp hai sao chính: phải có thật trên hai vòng cứng
                    assert any(_dung_the(d["dk"], s, x[TEN_VN[s]], {"vi_tri": {ma[t]: i for t, i in x.items()}}) for x in vong), (s, d)
    assert all((x["Phá Quân"] - x["Thiên Tướng"]) % 12 == 6 for x in vong)       # hai lời dẫn dựa vào điều này


def test_sao_phu_ngu_hanh_va_nam_bac_dau():
    a, b = (vi_sao(t, "thien_di", "ra ngoài có người giúp") for t in ("Tả Phụ", "Tả Phù"))
    assert a and b and a["loi"].replace("Tả Phụ", "Tả Phù") == b["loi"]
    ds = {d["theo"]: vi_sao(TEN_VN[s], d["cung"], d["y"]) for s, v in bang().items() for d in v["dan"] if d.get("theo")}
    assert "vào hành" in ds["hanh"]["loi"] and "Đẩu" in ds["dau"]["loi"] and all("trang" in x["nguon"] for x in ds.values())
    assert all("bằng chữ" not in vi_sao(TEN_VN.get(s, "Thiên Mã"), d["cung"], d["y"])["loi"] for s, v in bang().items() if v.get("phu") for d in v["dan"])


def test_khung_tinh_tu_phep_an_sao():
    assert len(_lech()) == 6 * 5 + 8 * 7                                    # hai vòng: 6 sao và 8 sao
    assert _lech()["Thiên Tướng", "Phá Quân"] == _lech()["Thiên Phủ", "Thất Sát"] == 6
    assert {_lech()["Thất Sát", "Phá Quân"], _lech()["Thất Sát", "Tham Lang"]} == {4, 8}
    keo = {x["cung"]: x["sao"] for x in khung(LA)["keo_theo"]}
    assert khung(LA)["sao"] == ["Thiên Tướng"]
    assert keo["Thiên Di"] == ["Phá Quân"] and keo["Phu Thê"] == ["Tham Lang"] and keo["Tài Bạch"] == ["Thiên Phủ"]


def test_khung_dung_tren_moi_the_sao():
    from engine.tu_vi.an_sao import place_14_chinh_tinh
    from engine.tu_vi.viet_names import vi_palace
    ma = {v: k for k, v in TEN_VN.items()}
    for tv in range(12):
        vt = place_14_chinh_tinh(tv)
        for menh in range(12):
            k = khung({"vi_tri": {ma[s]: i for s, i in vt.items()}, "menh": menh})
            assert k and k["o"] in ("Mệnh", "Thiên Di")
            cho = {vi_palace(c): (menh + i) % 12 for i, c in enumerate(VONG_CUNG)}
            assert all(vt[s] == cho[k["o"]] for s in k["sao"])
            assert all(vt[s] == cho[x["cung"]] for x in k["keo_theo"] for s in x["sao"]), (tv, menh)


def test_phan_gap_nhau_mang_theo_vi_sao(monkeypatch):
    from engine.tinh_hoa import dong_dang
    y = "ngay thẳng, giữ lời, có trách nhiệm"
    monkeypatch.setattr(dong_dang, "_bang", lambda: {("menh", "Ngay."): [(y, True)], ("menh", "Rất ngay."): [(y, True)]})
    c = [{"atom_id": i, "loi": l, "nguon": [n], "sao": "Thiên Tướng", "chua_chac": "", "muon": False} for i, l, n in ((1, "Ngay.", "Trung Châu, trang 1"), (2, "Rất ngay.", "Hàm Số, trang 2"))]
    ra = gom(c, "menh", LA, dong_dang.IDX_TO_CHI[5])
    assert [v["bac"] for v in ra[0]["vi_sao"]] == ["sach"]                  # hai câu cùng một sao: chỉ một lời "vì sao"


def test_tep_du_lieu_ghi_ro_nguon():
    d = json.loads(TEP.read_text(encoding="utf-8"))
    assert "quyển 1" in d["nguon"] and "chữ Hán" in d["nguon"]


def test_bo_giu_luon_doi_mat_bo_pha():
    """Thiên Phủ, Thiên Tướng nằm trên một tam hợp; Thất Sát, Phá Quân, Tham Lang nằm trọn trên tam hợp đối diện."""
    from engine.tu_vi.an_sao import place_14_chinh_tinh
    for tv in range(12):
        c = place_14_chinh_tinh(tv)
        giu, pha = {c[s] % 4 for s in ("Thiên Phủ", "Thiên Tướng")}, {c[s] % 4 for s in ("Thất Sát", "Phá Quân", "Tham Lang")}
        assert len(giu) == len(pha) == 1 and (giu.pop() + 2) % 4 == pha.pop()
