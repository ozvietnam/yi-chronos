"""Hồi quy Đợt 190: trợ hàm `muc_toan_thu_co_bu` và kiểm độ sáng theo nguồn sách ở `cau_sach._trai_do_sang`."""
from __future__ import annotations

from unittest.mock import patch

from engine.tu_vi import cau_sach, hoa_ky, mieu_vuong_ham as mvh


def test_muc_toan_thu_co_bu_va_hoa_ky_dung_chung() -> None:
    # 7 ô bổ sung từ lời quyển 2 (hình vẽ trống)
    assert mvh.muc_theo_sach("Thất Sát", "Mùi", "toan_thu") is None
    assert mvh.muc_toan_thu_co_bu("Thất Sát", "Mùi") == "miếu"
    assert mvh.muc_toan_thu_co_bu("Thiên Cơ", "Mùi") == "hãm"
    assert mvh.muc_toan_thu_co_bu("Thái Dương", "Tỵ") == "vượng"
    assert hoa_ky._muc("Thất Sát", "Mùi") == "miếu"
    assert hoa_ky.o_van_han("Thất Sát", "Mùi") is not None


def test_cau_sach_trai_do_sang_theo_nguon_va_bat_dac() -> None:
    van_toi = "Chỗ này lạc hãm, tình anh em khó mặn."
    # Tân Biên & Trung Châu: Tham Lang @ Sửu = miếu (trái với câu "lạc hãm")
    assert cau_sach._trai_do_sang(van_toi, "Tham Lang", "suu") is True
    assert cau_sach._trai_do_sang(van_toi, "Tham Lang", "suu", ["Tân Biên, trang 5"]) is True
    assert cau_sach._trai_do_sang(van_toi, "Tham Lang", "suu", ["Trung Châu, quyển 1, trang 32"]) is True
    # Toàn Thư (hình Q2): Tham Lang @ Sửu = lợi (giữa — không trái câu "lạc hãm")
    assert cau_sach._trai_do_sang(van_toi, "Tham Lang", "suu", ["Toàn Thư (dịch từ chữ Hán), quyển 1, trang 15"]) is False
    # Pha trộn nhiều sách thì giữ mặc định Tân Biên
    assert cau_sach._trai_do_sang(
        van_toi, "Tham Lang", "suu", ["Toàn Thư, tr. 15", "Tân Biên, tr. 5"]
    ) is True
    # Phân loại "bất đắc" TRƯỚC "đắc": câu "miếu vượng" phải bị coi là trái khi sao ở mức "bất đắc"
    van_sang = "Ở đây sao miếu vượng, rực rỡ."
    with patch.object(mvh, "muc_toan_thu_co_bu", return_value="bất đắc"):
        assert cau_sach._trai_do_sang(van_sang, "Thái Dương", "ty", ["Toàn Thư, quyển 1, trang 20"]) is True
        assert cau_sach._trai_do_sang(van_toi, "Thái Dương", "ty", ["Toàn Thư, quyển 1, trang 20"]) is False
