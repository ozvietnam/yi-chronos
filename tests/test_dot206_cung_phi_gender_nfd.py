"""Kiểm thử Đợt 206: vá lỗi P1 âm thầm coi giới tính 'nữ' dạng Unicode NFD là 'nam' trong cung_phi()."""

from __future__ import annotations

import unicodedata

from engine.bat_tu.gieo_duyen import cung_phi


def test_cung_phi_nfd_female_matches_nfc_across_60_years() -> None:
    """NFD 'nữ', '  NỮ  ', 'nu', 'female', 'f' phải cho đúng cùng Cung Phi nữ trên trọn 60 năm."""
    nfd_nu = unicodedata.normalize("NFD", "nữ")
    assert nfd_nu != "nữ"

    for year in range(1964, 2024):
        expected = cung_phi(year, "nữ")
        for variant in (nfd_nu, f"  {nfd_nu.upper()}  ", "NỮ", "nu", "female", "f"):
            assert cung_phi(year, variant) == expected, f"Sai ở năm {year}, variant={variant!r}"

    # Kiểm chứng trực tiếp ca 1990 từng bị lật nhầm Tây Tứ (Cấn) -> Đông Tứ (Khảm)
    assert cung_phi(1990, nfd_nu)["quai"] == "Cấn"
    assert cung_phi(1990, nfd_nu)["menh_group"] == "tay"

    # Kiểm chứng thêm chế độ balanced ở năm Trung Cung 5 (1990 nữ classical=Cấn 8, balanced=Ly 9)
    assert cung_phi(1990, nfd_nu, trung_cung_mode="balanced") == cung_phi(1990, "nữ", trung_cung_mode="balanced")
