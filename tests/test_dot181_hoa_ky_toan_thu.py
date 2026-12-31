"""Hồi quy Đợt 181 (từ Chuyên khảo 45 & 75):
`hoa_ky.py` trích dẫn «Toàn Thư» quyển 2, tr. 124 nên tra đúng bảng «Toàn Thư» quyển 2
(hình vẽ + 7 ô trống bổ sung từ lời quyển 2), không dùng bảng Tân Biên.
"""
from __future__ import annotations

from engine.tu_vi import hoa_ky as hk, mieu_vuong_ham as mvh
from engine.tu_vi.an_sao import BRANCHES_TVI as CHI

CHINH_14 = (
    "Tử Vi", "Thiên Cơ", "Thái Dương", "Vũ Khúc", "Thiên Đồng", "Liêm Trinh", "Thiên Phủ",
    "Thái Âm", "Tham Lang", "Cự Môn", "Thiên Tướng", "Thiên Lương", "Thất Sát", "Phá Quân",
)


def test_o_van_han_matches_toan_thu_q2_with_bu() -> None:
    bu_map = {
        (r["sao"], r["chi"]): r["muc"]
        for r in (mvh._load_hinh().get("loi_quyen_2") or {}).get("bu") or []
    }
    mieu_count = 0
    for sao in CHINH_14:
        for chi in CHI:
            tt = mvh.muc_theo_sach(sao, chi, "toan_thu")
            if tt is None:
                tt = bu_map.get((sao, mvh._CHI_MA.get(chi, chi)))
            expected = tt == "miếu"
            actual = hk.o_van_han(sao, chi) is not None
            assert actual == expected, f"Lệch {sao}@{chi}: expected={expected} (TT={tt})"
            if actual:
                mieu_count += 1
    assert mieu_count == 49
    # Điểm đảo cực nổi bật từ Chuyên khảo 75
    assert hk.o_van_han("Thất Sát", "Tuất") is not None
    assert hk.o_van_han("Thất Sát", "Mùi") is not None


def test_o_la_goc_matches_toan_thu_nhom_sang() -> None:
    for sao in ("Thái Dương", "Thái Âm"):
        for chi in CHI:
            res = hk.o_la_goc(sao, chi)
            if chi in hk.CHO_SANG[sao]:
                assert res is not None and res["nhe"] is True
            elif mvh.nhom_sang(sao, chi, "toan_thu") == "toi":
                assert res is not None and res["nhe"] is False
            else:
                assert res is None, f"Không nên báo nặng cho {sao}@{chi}: {res}"
    # 3 điểm đổi rõ so với bảng Tân Biên cũ
    assert hk.o_la_goc("Thái Dương", "Sửu")["nhe"] is False
    assert hk.o_la_goc("Thái Dương", "Thân") is None
    assert hk.o_la_goc("Thái Dương", "Dậu") is None
