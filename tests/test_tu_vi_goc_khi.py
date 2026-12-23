"""ADR-0020: phần "vì sao" dẫn từ khí của sao và khung cứng của 14 sao. Không cần wiki.sqlite3."""
from __future__ import annotations

import json
import re

import pytest

from engine.tinh_hoa.dong_dang import Y, gom
from engine.tinh_hoa.goc_khi import TEP, VONG_CUNG, _lech, bang, bang_ten, khung, vi_sao
from engine.tu_vi.khop_la import TEN_VN

LA = {"vi_tri": {"thien_tuong": 5, "loc_ton": 5, "pha_quan": 11, "vu_khuc": 11}, "menh": 5, "gioi": "M"}


def test_bang_dung_khuon():
    assert {TEN_VN[s] for s in bang()} == set(bang_ten())          # đủ 14 sao, không thừa
    y_co = {(c, y) for c, ds in Y.items() for y, _ in ds}
    trai = {(c, y): t for c, ds in Y.items() for y, t in ds if t}
    for s, v in bang().items():
        assert v["khi"] and v["nghia"] and v["loi"] and 23 <= v["trang"] <= 36, s
        co = [(d["cung"], d["y"]) for d in v["dan"]]
        assert len(set(co)) == len(co), s
        for d in v["dan"]:
            assert (d["cung"], d["y"]) in y_co, (s, d)
            assert (d["cung"], trai.get((d["cung"], d["y"]))) not in co, (s, d)      # một khí không dẫn ra hai điều trái nhau
            assert ("loi" in d and 23 <= d["trang"] <= 36) if d["bac"] == "sach" else (d["bac"] == "suy" and d["ly"] and "loi" not in d), (s, d)
            assert not re.search(r"(?<!\w)(?:sẽ|chắc chắn|nhất định)(?!\w)", d.get("ly", "")), (s, d)       # lời của mình không đoán chắc


def test_noi_ro_dau_la_loi_sach_dau_la_suy_ra():
    a = vi_sao("Cự Môn", "phu_mau", "khó gần hoặc xa cha mẹ sớm")
    assert a["bac"] == "sach" and "ở Phụ Mẫu thì bị bỏ rơi" in a["loi"] and a["nguon"].endswith("trang 32")
    b = vi_sao("Phá Quân", "menh", "thích đổi mới, không chịu ngồi yên")
    assert b["bac"] == "suy" and "“hao”" in b["loi"] and "Sách gốc nói" not in b["loi"]


@pytest.mark.parametrize("sao, cung, y", [
    ("Thái Dương", "phu_the", "nên cưới muộn, hoặc duyên đến muộn"),       # nhiều sách nói, nhưng chưa dẫn được
    ("Lộc Tồn", "menh", "sống lâu"),                                       # ngoài 14 sao chính
    ("Cả cung Mệnh", "menh", "sống lâu"),
])
def test_khong_dan_duoc_thi_im(sao, cung, y):
    assert vi_sao(sao, cung, y) is None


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
