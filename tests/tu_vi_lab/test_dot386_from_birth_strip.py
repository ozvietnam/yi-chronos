"""Đợt 386 — Strip khoảng trắng đầu/cuối cho chuỗi naive hợp lệ ở normalize_aware_birth_local."""
from __future__ import annotations

from engine.tu_vi.from_birth import (
    cast_la_so_from_birth,
    nam_am_lich,
    normalize_aware_birth_local,
    tuoi_mu,
)


def test_normalize_strips_valid_naive_and_keeps_space_format() -> None:
    assert normalize_aware_birth_local(" 1990-08-14 10:30 ", "Asia/Ho_Chi_Minh") == "1990-08-14 10:30"
    assert normalize_aware_birth_local("  1990-01-15T10:00\t", "Asia/Ho_Chi_Minh") == "1990-01-15T10:00"
    assert normalize_aware_birth_local("1990-08-14 10:30", "Asia/Ho_Chi_Minh") == "1990-08-14 10:30"
    # Chuỗi sai định dạng vẫn giữ nguyên như hợp đồng Đợt 368
    assert normalize_aware_birth_local("not-a-date", "Asia/Ho_Chi_Minh") == "not-a-date"


def test_nam_am_lich_tuoi_mu_cast_accept_padded_naive_strings() -> None:
    assert nam_am_lich(" 1990-01-15T10:00 ", "Asia/Ho_Chi_Minh") == 1989
    assert nam_am_lich("1990-05-15 10:00 ", "Asia/Ho_Chi_Minh") == 1990
    assert tuoi_mu(" 1990-01-15T10:00 ", luc_xem=" 2027-01-01T22:00 ") == 38
    assert tuoi_mu("1990-05-15T10:00 ", luc_xem="2027-01-01T22:00") == 37

    clean_ls = cast_la_so_from_birth(birth_datetime_local="1990-05-15T10:30", gender="nam")
    padded_ls = cast_la_so_from_birth(birth_datetime_local="  1990-05-15T10:30  ", gender="nam")
    assert padded_ls["hour_branch"] == clean_ls["hour_branch"]
    assert padded_ls["menh_branch"] == clean_ls["menh_branch"]
    assert padded_ls["cuc"] == clean_ls["cuc"]
