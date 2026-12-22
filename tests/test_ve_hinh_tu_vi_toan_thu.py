"""Hình vẽ lại của «紫微斗数全书» (scripts/ve_hinh_tu_vi_toan_thu.py): số liệu chép từ sách phải khớp phép tính và khớp máy an sao."""
import copy
import importlib.util
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from engine.tu_vi import an_sao as A

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "scripts"))
_spec = importlib.util.spec_from_file_location("ve_hinh_tu_vi_toan_thu", GOC / "scripts" / "ve_hinh_tu_vi_toan_thu.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)
D = m.doc()


def test_tu_kiem_sach_va_nam_hinh_du_150_o():
    assert m.tu_kiem(D) == []
    assert sum(len(ds) for b in D["cuc"].values() for ds in b["cung"].values()) == 150


def test_150_o_sach_in_khop_phep_an_tu_vi_cua_may():
    """Nếu bài này đỏ sau khi đổi engine/tu_vi/an_sao.py: máy đang an Tử Vi khác năm hình định Cục của sách gốc."""
    for ten, so, _ in m.CUC:
        for chi, ds in D["cuc"][ten]["cung"].items():
            for ngay in ds:
                assert m.CHI_HAN[A.tu_vi_position(so, ngay)] == chi, (ten, ngay)


def test_thien_phu_cua_may_doi_tu_vi_qua_truc_dan_than_nhu_hinh_sach():
    for tu_vi in range(12):
        assert A.thien_phu_position(tu_vi) == m.phu_doi(tu_vi)
    assert m.CHI_HAN[m.phu_doi(m.CHI_HAN.index("丑"))] == "卯"  # ví dụ của sách


def test_vi_du_trong_khung_cach_tinh():
    vt, muon, q = m.quy_tac(4, 6)  # Kim tứ cục, ngày 6: mượn 2, thương 2, tới Mão rồi tiến 2 cung
    assert (m.CHI_VIET[vt], muon, q) == ("Tỵ", 2, 2)
    assert m.CHI_VIET[m.quy_tac(2, 1)[0]] == "Sửu" and m.CHI_VIET[m.quy_tac(6, 1)[0]] == "Dậu"  # mượn lẻ thì lùi


@pytest.mark.parametrize("sua", ["doi_cung", "thieu_ngay", "phu_sai"])
def test_tu_kiem_bat_duoc_ban_chep_sai(sua):
    d = copy.deepcopy(D)
    if sua == "doi_cung":  # chép nhầm ngày 6 của Kim tứ cục sang cung Ngọ
        d["cuc"]["金四局"]["cung"]["巳"].remove(6)
        d["cuc"]["金四局"]["cung"]["午"].append(6)
    elif sua == "thieu_ngay":
        d["cuc"]["土五局"]["cung"]["子"].remove(7)
    else:
        d["tu_vi_thien_phu"]["hinh"]["紫"][0], d["tu_vi_thien_phu"]["hinh"]["府"][0] = "酉", "巳"
    assert m.tu_kiem(d)


@pytest.mark.parametrize("muc", m.HINH, ids=[h[0] for h in m.HINH])
def test_hinh_trong_kho_la_svg_doc_duoc_va_trung_voi_ban_ma_ve_ra(muc):
    ten, trang, nhan, thay, ham = muc
    svg = ham(D)
    ET.fromstring(svg)
    assert "trang in" in svg and "Tự kiểm" in svg and "người vẽ thêm" in svg
    tep = GOC / "docs/hinh/tu-vi-toan-thu" / f"{ten}.svg"
    assert tep.read_text(encoding="utf-8") == svg, "hình trong kho khác bản mã vẽ ra: chạy lại scripts/ve_hinh_tu_vi_toan_thu.py"


def test_so_hinh_lien_tuc():
    assert [h[0][:3] for h in m.HINH] == [f"h{i:02d}" for i in range(1, len(m.HINH) + 1)]
