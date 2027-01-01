"""Kiểm thử Đợt 279 (`decisions/0053`): bổ sung trung thực 4 lối dẫn `bac: "suy"` (`khong_dan.so` 80→76, `chua_ro` 18→15, `nguoc` 32→31)."""
from __future__ import annotations

import json
from pathlib import Path

from engine.tinh_hoa.goc_khi import vi_sao
from engine.tu_vi.an_sao import place_14_chinh_tinh
from engine.tu_vi.khop_la import TEN_VN


def test_dot279_4_loi_dan_moi_va_khong_giao_nhau_vong_12() -> None:
    goc = json.loads(
        (Path(__file__).resolve().parents[2] / "data/tu_vi/goc_khi.json").read_text(encoding="utf-8")
    )
    so = goc["khong_dan"]["so"]
    assert len(so) == 76
    assert sum(1 for x in so if x["vi"] == "chua_ro") == 15
    assert sum(1 for x in so if x["vi"] == "nguoc") == 31

    assert vi_sao("Văn Khúc", "phu_the", "người bạn đời có ngoại hình")["bac"] == "suy"
    assert vi_sao("Thiên Tướng", "phu_the", "người bạn đời có ngoại hình")["bac"] == "suy"
    assert vi_sao("Thất Sát", "tu_tuc", "có con muộn")["bac"] == "suy"

    # Kiểm chứng liem_trinh|tai_bach (`co:thien_phu`) loại trừ hoàn toàn đối nghĩa (`hoi:vu_khuc hoi:pha_quan`) trên 12 lá
    ma = {v: k for k, v in TEN_VN.items()}
    giu_hits, mat_hits = [], []
    for tv in range(12):
        vt = {ma[k]: v for k, v in place_14_chinh_tinh(tv).items()}
        lt = vt["liem_trinh"]
        la = {"vi_tri": vt}
        a = vi_sao("Liêm Trinh", "tai_bach", "giữ được tiền, tích lũy dần", la, lt)
        b = vi_sao("Liêm Trinh", "tai_bach", "tiền vào rồi ra, khó giữ", la, lt)
        assert not (a and b), tv
        if a:
            assert a["bac"] == "suy"
            giu_hits.append(tv)
        if b:
            mat_hits.append(tv)
    assert giu_hits == [0, 6]
    assert len(mat_hits) == 8
