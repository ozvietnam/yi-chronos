"""Đợt 368 — Chuẩn hóa chuỗi ISO có offset (`Z`, `+09:00`...) trong `from_birth` và `song_la_gio_ty`.

Tránh lỗi 7 giờ khi truyền `1990-08-14T03:50Z` + `Asia/Ho_Chi_Minh` mà không truyền kinh độ
(trước đây `gio_mat_troi()` trả nguyên `03:50Z` → lập lá giờ Dần thay vì giờ Tỵ), đồng thời bảo toàn
dấu `+07:00` lịch sử VN (1943–1975) do `core.doi_gio.gio_chuan()` đã lùi sẵn.
"""
from __future__ import annotations

import pytest

from core import doi_gio
from engine.tu_vi.from_birth import (
    cast_chieu_dom_from_birth,
    cast_la_so_from_birth,
    nam_am_lich,
    normalize_aware_birth_local,
)
from engine.tu_vi.song_la_gio_ty import dung_song_la_da_ty, la_khung_da_ty


def test_aware_utc_without_lon_matches_local_vn_chart() -> None:
    c_utc = cast_la_so_from_birth(
        birth_datetime_local="1990-08-14T03:50Z",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    c_local = cast_la_so_from_birth(
        birth_datetime_local="1990-08-14T10:50:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    assert c_utc["hour_branch"] == "Tỵ"
    assert c_utc["hour_branch"] == c_local["hour_branch"]
    assert c_utc["menh_branch"] == c_local["menh_branch"]
    assert c_utc["chinh_tinh"] == c_local["chinh_tinh"]

    cd_utc = cast_chieu_dom_from_birth(
        birth_datetime_local="1990-08-14T03:50Z",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    cd_local = cast_chieu_dom_from_birth(
        birth_datetime_local="1990-08-14T10:50:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    assert cd_utc == cd_local


def test_aware_utc_and_offset_match_tokyo_and_etc_gmt8() -> None:
    c_z = cast_la_so_from_birth(
        birth_datetime_local="1990-08-14T01:50Z",
        timezone="Asia/Tokyo",
        gender="nam",
        birth_longitude=139.69,
    )
    c_local = cast_la_so_from_birth(
        birth_datetime_local="1990-08-14T10:50:00",
        timezone="Asia/Tokyo",
        gender="nam",
        birth_longitude=139.69,
    )
    assert c_z["hour_branch"] == "Ngọ"
    assert c_z == c_local

    assert normalize_aware_birth_local("1990-08-14T11:50+09:00", "Etc/GMT-8") == "1990-08-14T10:50:00"
    assert normalize_aware_birth_local("1990-08-14T16:30z", "Asia/Ho_Chi_Minh") == "1990-08-14T23:30:00"
    assert normalize_aware_birth_local("2026-01-01T10:30:00.123456Z", "Asia/Ho_Chi_Minh") == "2026-01-01T17:30:00"


def test_song_la_da_ty_detects_aware_utc_night_zi() -> None:
    # 16:30Z = 23:30 Asia/Ho_Chi_Minh (khung Dạ Tý)
    assert la_khung_da_ty("1990-08-14T16:30Z", timezone="Asia/Ho_Chi_Minh") is True
    assert la_khung_da_ty("1990-08-14T16:30z", timezone="Asia/Ho_Chi_Minh") is True
    res_z = dung_song_la_da_ty(birth_datetime_local="1990-08-14T16:30Z", timezone="Asia/Ho_Chi_Minh")
    res_local = dung_song_la_da_ty(birth_datetime_local="1990-08-14T23:30:00", timezone="Asia/Ho_Chi_Minh")
    assert res_z["la_a"]["chinh_tinh"] == res_local["la_a"]["chinh_tinh"]
    assert res_z["la_b"]["chinh_tinh"] == res_local["la_b"]["chinh_tinh"]


def test_preserves_adr0040_historical_vn_plus07_stamp() -> None:
    shifted = doi_gio.gio_chuan("1970-06-15T07:30:00", "Etc/GMT-8")
    assert shifted == "1970-06-15T06:30:00+07:00"
    assert normalize_aware_birth_local(shifted, "Asia/Ho_Chi_Minh") == shifted

    c_shifted = cast_la_so_from_birth(birth_datetime_local=shifted, timezone="Asia/Ho_Chi_Minh", gender="nam")
    c_raw = cast_la_so_from_birth(birth_datetime_local="1970-06-15T07:30:00", timezone="Etc/GMT-8", gender="nam")
    assert c_shifted["hour_branch"] == "Mão"
    assert c_shifted == c_raw

    # 12/1942 +07:00 giữ nguyên không lùi đúp
    assert normalize_aware_birth_local("1942-12-31T23:30:00+07:00", "Asia/Ho_Chi_Minh") == "1942-12-31T23:30:00+07:00"


def test_historical_vn_aware_utc_matches_doi_gio_zero_regression() -> None:
    # Giao thừa 1970: 15:30Z = 22:30+07:00 (còn năm Kỷ Dậu 1969, giờ Hợi)
    assert nam_am_lich("1970-02-05T15:30Z", "Asia/Ho_Chi_Minh") == 1969
    c_tet = cast_la_so_from_birth(birth_datetime_local="1970-02-05T15:30Z", timezone="Asia/Ho_Chi_Minh", gender="nam")
    assert c_tet["year_stem"] == "Kỷ" and c_tet["year_branch"] == "Dậu" and c_tet["hour_branch"] == "Hợi"

    # 23:30Z -> 06:30+07:00 Mão; 16:30Z -> 23:30+07:00 Dạ Tý
    c_mao = cast_la_so_from_birth(birth_datetime_local="1970-06-14T23:30Z", timezone="Asia/Ho_Chi_Minh", gender="nam")
    assert c_mao["hour_branch"] == "Mão"
    assert la_khung_da_ty("1970-06-14T16:30Z", timezone="Asia/Ho_Chi_Minh") is True
    assert la_khung_da_ty("1975-06-12T16:30Z", timezone="Etc/GMT-8") is True

    # Biên 1955-06-30T17:30Z + Etc/GMT-8 -> 1955-07-01T00:30+07:00 Tý
    c_55 = cast_la_so_from_birth(birth_datetime_local="1955-06-30T17:30Z", timezone="Etc/GMT-8", gender="nam")
    assert c_55["hour_branch"] == "Tý"

    # Hà Nội 1970 +00:00 không bị nhảy +1h; chữ thường etc/gmt-8 cũng chuẩn về +07:00
    assert normalize_aware_birth_local("1970-06-15T00:30Z", "etc/gmt-8") == "1970-06-15T07:30:00+07:00"
    c_hn = cast_la_so_from_birth(
        birth_datetime_local="1970-06-15T00:30Z",
        timezone="Asia/Ho_Chi_Minh",
        birth_province="Hà Nội",
        gender="nam",
    )
    assert c_hn["hour_branch"] == "Thìn"


def test_naive_and_invalid_timezone_edge_cases() -> None:
    assert normalize_aware_birth_local("1990-08-14", "Asia/Ho_Chi_Minh") == "1990-08-14"
    assert normalize_aware_birth_local("1990-08-14 10:30", "Asia/Ho_Chi_Minh") == "1990-08-14 10:30"
    assert normalize_aware_birth_local("1990-08-14T03:50:00z", "   ") == "1990-08-14T10:50:00"
    assert normalize_aware_birth_local("1990-08-14T03:50:00,123456z", "Asia/Ho_Chi_Minh") == "1990-08-14T10:50:00"
    for bad in ("1990-08-14T03:50:00zz", "1990-08-14T03:50:00 z", "1990-08-14z", "1990-08-14Z"):
        assert normalize_aware_birth_local(bad, "Asia/Ho_Chi_Minh") == bad
    with pytest.raises(ValueError):
        normalize_aware_birth_local("1990-08-14T03:50Z", "Invalid/Zone")
