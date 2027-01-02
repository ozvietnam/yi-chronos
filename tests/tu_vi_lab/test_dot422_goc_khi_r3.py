"""Kiểm thử Đợt goc_khi vòng 3 (decisions/0057): bổ sung trung thực 5 lối dẫn `bac: "suy"` (`khong_dan` 76→71, `chua_ro` 15→10)."""
from __future__ import annotations

import collections
import json
from pathlib import Path

from engine.tinh_hoa.goc_khi import vi_sao
from engine.tu_vi.an_sao import place_14_chinh_tinh
from engine.tu_vi.khop_la import TEN_VN

ROOT = Path(__file__).resolve().parents[2]
GOC_PATH = ROOT / "data/tu_vi/goc_khi.json"


def test_goc_khi_r3_counts_and_5_verified_derivations() -> None:
    goc = json.loads(GOC_PATH.read_text(encoding="utf-8"))
    so = goc["khong_dan"]["so"]
    assert len(so) <= 71
    cnt = collections.Counter(x["vi"] for x in so)
    assert cnt["chua_ro"] <= 10 and cnt["nguoc"] == 31 and cnt["so_dem"] == 19 and cnt["di_kem"] == 11

    ma = {v: k for k, v in TEN_VN.items()}
    vong = [{ma[k]: v for k, v in place_14_chinh_tinh(tv).items()} for tv in range(12)]

    # 1) Liêm Trinh + Thiên Phủ ở Thiên Di -> ra ngoài có người giúp (chỉ đúng khi đồng cung)
    lt_hits = [tv for tv, vt in enumerate(vong) if vi_sao("Liêm Trinh", "thien_di", "ra ngoài có người giúp", {"vi_tri": vt}, vt["liem_trinh"])]
    assert lt_hits == [0, 6]
    assert vi_sao("Liêm Trinh", "thien_di", "ra ngoài có người giúp", {"vi_tri": vong[0]}, vong[0]["liem_trinh"])["bac"] == "suy"

    # 2) Thiên Cơ hội Thiên Lương ở Thiên Di -> ra ngoài có người giúp
    tc_hits = [tv for tv, vt in enumerate(vong) if vi_sao("Thiên Cơ", "thien_di", "ra ngoài có người giúp", {"vi_tri": vt}, vt["thien_co"])]
    assert tc_hits == [1, 2, 3, 5, 7, 8, 9, 11]

    # 3) Thiên Đồng đơn thủ ở Tài Bạch -> tự tay làm ra tiền, trước khó sau dễ
    td_hits = [tv for tv, vt in enumerate(vong) if vi_sao("Thiên Đồng", "tai_bach", "tự tay làm ra tiền, trước khó sau dễ", {"vi_tri": vt}, vt["thien_dong"])]
    assert td_hits == [2, 3, 4, 8, 9, 10]

    # 4) Tham Lang đi cùng Hóa Kỵ ở Phụ Mẫu -> khó gần hoặc xa cha mẹ sớm
    vt = {"tham_lang": 4}
    assert vi_sao("Tham Lang", "phu_mau", "khó gần hoặc xa cha mẹ sớm", {"vi_tri": vt, "tu_hoa": {"hoa_ky": "tham_lang"}}, 4)["bac"] == "suy"
    assert vi_sao("Tham Lang", "phu_mau", "khó gần hoặc xa cha mẹ sớm", {"vi_tri": vt, "tu_hoa": {"hoa_ky": "cu_mon"}}, 4) is None

    # 5) Tham Lang đi cùng Hóa Lộc ở Thiên Di -> ra ngoài kiếm được tiền
    assert vi_sao("Tham Lang", "thien_di", "ra ngoài kiếm được tiền", {"vi_tri": vt, "tu_hoa": {"hoa_loc": "tham_lang"}}, 4)["bac"] == "suy"
    assert vi_sao("Tham Lang", "thien_di", "ra ngoài kiếm được tiền", {"vi_tri": vt, "tu_hoa": {"hoa_loc": "cu_mon"}}, 4) is None


def test_goc_khi_r4_toan_thu_q3_5_sach_and_5_honest_chua_ro() -> None:
    goc = json.loads(GOC_PATH.read_text(encoding="utf-8"))
    so = goc["khong_dan"]["so"]
    assert len(so) == 66
    cnt = collections.Counter(x["vi"] for x in so)
    assert cnt == {"chua_ro": 5, "nguoc": 31, "so_dem": 19, "di_kem": 11}
    for x in so:
        if x["vi"] == "chua_ro":
            assert isinstance(x.get("ghi_chu"), str) and len(x["ghi_chu"]) >= 20, x

    r1 = vi_sao("Cự Môn", "tai_bach", "tự tay làm ra tiền, trước khó sau dễ")
    assert r1["bac"] == "sach" and "quyển 3, trang 134" in r1["nguon"]

    r2 = vi_sao("Cự Môn", "tat_ach", "da, mụn nhọt, dị ứng")
    assert r2["bac"] == "sach" and "quyển 3, trang 135" in r2["nguon"]

    r3 = vi_sao("Liêm Trinh", "tat_ach", "tay chân, xương khớp, thương tích")
    assert r3["bac"] == "sach" and "quyển 3, trang 135" in r3["nguon"]

    r4 = vi_sao("Phá Quân", "tat_ach", "da, mụn nhọt, dị ứng")
    assert r4["bac"] == "sach" and "quyển 3, trang 136" in r4["nguon"]

    r5_hit = vi_sao("Thiên Cơ", "tat_ach", "da, mụn nhọt, dị ứng", {"vi_tri": {"thien_co": 2, "thai_am": 2}}, 2)
    assert r5_hit["bac"] == "sach" and "quyển 3, trang 135" in r5_hit["nguon"]
    assert vi_sao("Thiên Cơ", "tat_ach", "da, mụn nhọt, dị ứng", {"vi_tri": {"thien_co": 2, "thai_am": 5}}, 2) is None
