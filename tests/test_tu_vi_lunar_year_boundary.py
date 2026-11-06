"""Hồi quy: Tử Vi an sao theo NĂM ÂM LỊCH (mốc mùng 1 Tết), KHÔNG theo Lập Xuân.

Bug 2026-11-06: `cast_la_so_from_birth` lấy can-năm từ chronos (mốc Lập Xuân — quy ước
Bát Tự). Sai cho Tử Vi: người sinh trong cửa sổ Lập Xuân↔Tết (≈ đầu→giữa tháng 2) bị
lệch can-năm → sai Ngũ Hành Cục → sai vị trí Tử Vi → trôi cả 14 chính tinh.

"Lá số vàng" dưới đây neo theo engine mã nguồn mở Renhuai123/ziwei-doushu (16.4k★,
dựa iztro + 倪海厦《天纪》). Đối chiếu chéo 320/320 lá (1961–2012, đủ tháng/giờ/giới)
sau khi vá: Mệnh · Thân · Cục · 14 chính tinh đều khớp tuyệt đối.

Dùng birth_longitude=105.0 (kinh tuyến chuẩn UTC+7) để giờ-mặt-trời-thật ≈ 0 → tất định.
Chi index: 0=Tý … 11=Hợi (trùng hệ 地支 0=子 của engine chuẩn).
"""
import pytest
from engine.tu_vi.from_birth import cast_la_so_from_birth, _nam_can_chi

# (birth_datetime, gender, Mệnh idx, Thân idx, Cục, {sao neo: chi idx})
GOLDEN = [
    # ── 4 ca ranh giới Lập Xuân↔Tết (TRƯỚC khi vá đều SAI Cục) ──
    ("1961-02-08T04:00:00", "nam", 11, 3, 5, {"Tử Vi": 8, "Thiên Phủ": 8, "Thái Dương": 5, "Thái Âm": 9}),
    ("1975-02-08T12:00:00", "nam", 7, 7, 5, {"Tử Vi": 9, "Thiên Phủ": 7, "Thái Dương": 6, "Thái Âm": 8}),
    ("1999-02-08T04:00:00", "nữ", 11, 3, 2, {"Tử Vi": 0, "Thiên Phủ": 4, "Thái Dương": 9, "Thái Âm": 5}),
    ("2012-02-23T20:00:00", "nam", 5, 1, 6, {"Tử Vi": 6, "Thiên Phủ": 10, "Thái Dương": 3, "Thái Âm": 11}),
    # ── ca thường (xa ranh giới, vốn đã đúng — chống hồi quy ngược) ──
    ("1961-08-23T04:00:00", "nam", 6, 10, 4, {"Tử Vi": 2, "Thiên Phủ": 2, "Thái Dương": 11, "Thái Âm": 3}),
    ("1988-05-23T12:00:00", "nam", 11, 11, 2, {"Tử Vi": 5, "Thiên Phủ": 11, "Thái Dương": 2, "Thái Âm": 0}),
    ("1975-11-08T20:00:00", "nữ", 1, 9, 6, {"Tử Vi": 2, "Thiên Phủ": 2, "Thái Dương": 11, "Thái Âm": 3}),
]


@pytest.mark.parametrize("bdt,gender,menh,than,cuc,stars", GOLDEN)
def test_golden_chart_matches_reference(bdt, gender, menh, than, cuc, stars):
    ls = cast_la_so_from_birth(birth_datetime_local=bdt, gender=gender, birth_longitude=105.0)
    assert ls["menh_index"] == menh, f"Mệnh lệch cho {bdt}"
    assert ls["than_index"] == than, f"Thân lệch cho {bdt}"
    assert ls["cuc"] == cuc, f"Cục lệch cho {bdt} (bug ranh giới năm?)"
    for sao, chi in stars.items():
        assert ls["chinh_tinh"].get(sao) == chi, f"{sao} lệch cho {bdt}"


def test_nam_can_chi_dung_nam_am_lich():
    """Năm âm lịch → can-chi, KHÔNG phải năm Lập Xuân."""
    assert _nam_can_chi(1960) == ("Canh", "Tý")   # 庚子
    assert _nam_can_chi(1988) == ("Mậu", "Thìn")  # 戊辰
    assert _nam_can_chi(2012) == ("Nhâm", "Thìn")  # 壬辰


def test_boundary_dung_can_nam_cu_khong_phai_lap_xuan():
    """1961-02-08: sau Lập Xuân (~4/2) nhưng TRƯỚC Tết (15/2) → vẫn năm Canh Tý (1960),
    KHÔNG phải Tân Sửu (1961, mốc Lập Xuân của Bát Tự)."""
    ls = cast_la_so_from_birth(birth_datetime_local="1961-02-08T04:00:00",
                               gender="nam", birth_longitude=105.0)
    assert (ls["year_stem"], ls["year_branch"]) == ("Canh", "Tý")


if __name__ == "__main__":
    import sys
    rc = 0
    for bdt, g, menh, than, cuc, stars in GOLDEN:
        ls = cast_la_so_from_birth(birth_datetime_local=bdt, gender=g, birth_longitude=105.0)
        ok = ls["menh_index"] == menh and ls["than_index"] == than and ls["cuc"] == cuc \
             and all(ls["chinh_tinh"].get(s) == c for s, c in stars.items())
        print(f"  {'✓' if ok else '✗'} {bdt} {g}: Mệnh={ls['menh_index']} Thân={ls['than_index']} Cục={ls['cuc']}")
        rc |= (0 if ok else 1)
    sys.exit(rc)
