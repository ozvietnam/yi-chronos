# -*- coding: utf-8 -*-
"""Kiểm thử bất biến toán học & thiên văn Đợt 29 (200 năm 1900–2099):
1. Lạc Thư & Huyền Không Phi Tinh (`1900–2099`): hằng số ma phương 15, định thức 360,
   chủ tinh năm, Vận 8 (2004–2023) / Vận 9 (2024–2043) và nguyệt tinh tháng Giêng.
2. Bát Trạch Du Niên (`8 × 8 = 64` cặp): đối xứng song ánh tuyệt đối.
3. Mùng 1 Tết âm lịch (`2024–2032`) khớp đúng `sxtwl` (`01/01`).
4. Xông Đất `3.600` cặp Hoa Giáp (`2026–2030`) & `cung_phi` trọn 200 năm `1900–2099` (`400/400` Nam/Nữ,
   gồm giao mốc Lập Xuân `2000-02-03 → Khảm` / `2000-02-05 → Ly` sau khi PR `#319` đã gộp).
5. Thần Số Học Pytago qua mốc giao thế kỷ (`1999-12-31 → 2000-01-01`) & ngày nhuận `29/02`.
"""
from __future__ import annotations

from engine.bat_tu.gieo_duyen import cung_phi
from engine.phong_thuy.bat_trach import BITS_TO_QUAI, du_nien_star
from engine.phong_thuy.lac_thu_phi_tinh import (
    nguyet_tinh_center,
    nien_tinh_center,
    van_of_year,
    verify_lo_shu_properties,
)
from engine.phong_thuy.trach_nhat import analyze_trach_nhat_day
from engine.phong_thuy.xong_dat import audit_xong_dat_base_rates
from engine.than_so.cast import cast_than_so

_QUAI_NUM = {1: "Khảm", 2: "Khôn", 3: "Chấn", 4: "Tốn", 6: "Càn", 7: "Đoài", 8: "Cấn", 9: "Ly"}


def test_lac_thu_and_phi_tinh_200_years() -> None:
    props = verify_lo_shu_properties()
    assert props["all_equal_15"] is True and props["determinant"] == 360
    for y in range(1900, 2100):
        expected_star = ((2000 - y) + 9) % 9 or 9
        assert nien_tinh_center(y) == expected_star, y
        if 2004 <= y <= 2023:
            assert van_of_year(y) == 8, y
        elif 2024 <= y <= 2043:
            assert van_of_year(y) == 9, y
    for y in range(2024, 2030):
        bi = (y - 4) % 12
        exp_m1 = 8 if bi in (0, 3, 6, 9) else (5 if bi in (1, 4, 7, 10) else 2)
        assert nguyet_tinh_center(y, 1) == exp_m1, y


def test_bat_trach_8x8_symmetric_bijection() -> None:
    quais = list(BITS_TO_QUAI.values())
    assert len(quais) == 8
    for q1 in quais:
        seen = []
        for q2 in quais:
            s12 = du_nien_star(q1, q2)["ten"]
            s21 = du_nien_star(q2, q1)["ten"]
            assert s12 == s21, (q1, q2, s12, s21)
            seen.append(s12)
        assert len(set(seen)) == 8, (q1, seen)
        assert du_nien_star(q1, q1)["ten"] == "Phục Vị", q1
    assert du_nien_star("Càn", "Khôn")["ten"] == "Diên Niên"
    assert du_nien_star("Càn", "Đoài")["ten"] == "Sinh Khí"
    assert du_nien_star("Khảm", "Ly")["ten"] == "Diên Niên"


def test_tet_mung1_2024_2032_sxtwl_exact() -> None:
    expected = {
        2024: "2024-02-10",
        2025: "2025-01-29",
        2026: "2026-02-17",
        2027: "2027-02-06",
        2028: "2028-01-26",
        2029: "2029-02-13",
        2030: "2030-02-03",  # sxtwl UTC+8 (Trung Quốc); lịch VN UTC+7 là 2030-02-02 (Sóc 16:07 UTC ngày 02/02)
        2031: "2031-01-23",
        2032: "2032-02-11",
    }
    for yr, iso in expected.items():
        info = analyze_trach_nhat_day(iso)
        assert (info.get("lunar") or {}).get("label") == "01/01", (yr, iso, info.get("lunar"))


def test_xong_dat_3600_and_cung_phi_1900_2099() -> None:
    for ty in range(2026, 2031):
        br = audit_xong_dat_base_rates(ty)
        assert br["total_pairs"] == 3600, (ty, br)
    for y in range(1900, 2100):
        for gender in ("nam", "nữ"):
            raw = ((1 - (y - 1900)) % 9) if gender == "nam" else ((5 + (y - 1900)) % 9)
            n = raw or 9
            if n == 5:
                n = 2 if gender == "nam" else 8
            assert cung_phi(y, gender)["quai"] == _QUAI_NUM[n], (y, gender)
    assert cung_phi("2000-02-03T12:00:00", "nam")["quai"] == "Khảm"
    assert cung_phi("2000-02-05T12:00:00", "nam")["quai"] == "Ly"


def test_than_so_century_and_leap_day() -> None:
    cases = (
        ("1999-12-31", 8, 9),
        ("2000-01-01", 4, 4),
        ("2000-02-29", 6, 6),
        ("2024-02-29", 3, 6),
    )
    for iso, exp_lp, exp_py in cases:
        res = cast_than_so("AN THANH LE", iso, system="pythagorean", target_year=2027, as_of="2027-02-06")
        assert res["core"]["life_path"]["value"] == exp_lp, iso
        assert res["cycles"]["personal_year"]["value"] == exp_py, iso
