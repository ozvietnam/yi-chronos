"""Đợt 369 — Chuẩn hóa khoảng trắng & hoa-thường bí danh múi giờ VN + hậu tố 'z' trong `core/doi_gio.py`."""
from __future__ import annotations

from datetime import datetime

import pytest

from core import doi_gio
from engine.tu_vi.holistic_verifier import verify_holistic_tu_vi_from_birth


@pytest.mark.parametrize(
    "tz",
    [
        "Asia/Ho_Chi_Minh",
        " Asia/Ho_Chi_Minh ",
        "aSiA/hO_cHi_mInH",
        "asia/saigon",
        "  etc/gmt-7  ",
        "etc/gmt-8",
        "  ETC/GMT-8 ",
    ],
)
def test_o_viet_nam_case_and_whitespace_insensitive(tz: str) -> None:
    assert doi_gio.o_viet_nam(tz) is True


def test_non_vn_tz_preserved_and_trimmed() -> None:
    assert doi_gio.o_viet_nam("Asia/Bangkok") is False
    assert doi_gio.o_viet_nam("  Asia/Tokyo  ") is False
    assert doi_gio.mui_hien_tai("  Asia/Tokyo  ") == "Asia/Tokyo"
    assert doi_gio.mui_dung(datetime(1990, 8, 14, 10, 50), "  etc/gmt-8  ") == doi_gio.MUI_CHUNG


def test_gio_chuan_historical_vn_lowercase_and_whitespace_and_z() -> None:
    assert doi_gio.gio_chuan("1970-06-15T07:30:00", "etc/gmt-8") == "1970-06-15T06:30:00+07:00"
    assert doi_gio.gio_chuan("1970-06-15T07:30:00", " Asia/Ho_Chi_Minh ", "nam") == "1970-06-15T06:30:00+07:00"
    assert doi_gio.gio_chuan("1970-06-15T07:30:00", "aSiA/hO_cHi_mInH", "nam") == "1970-06-15T06:30:00+07:00"
    assert doi_gio.gio_chuan("1970-06-15T00:30:00z", "etc/gmt-8") == "1970-06-15T07:30:00+07:00"

    # Khớp tuyệt đối giữa giờ mặt trời và giờ lập lá khi có khoảng trắng/hoa-thường quanh timezone
    from engine.tu_vi.from_birth import cast_la_so_from_birth

    hv = verify_holistic_tu_vi_from_birth(
        birth_datetime_local="1970-06-15T07:30:00",
        gender="nam",
        timezone=" Asia/Ho_Chi_Minh ",
        birth_province="TP. Hồ Chí Minh",
    )
    g = hv["gio_mat_troi_that"]
    ls = cast_la_so_from_birth(
        birth_datetime_local="1970-06-15T07:30:00",
        gender="nam",
        timezone=" Asia/Ho_Chi_Minh ",
        birth_province="TP. Hồ Chí Minh",
    )
    assert g["clock_datetime"] == "1970-06-15T06:30"
    assert g["solar_hour_branch"] == "Mão"
    assert ls["hour_branch"] == "Mão"


def test_doi_gio_empty_whitespace_boundaries_and_malformed_z() -> None:
    for empty in (None, "", "   "):
        assert doi_gio.o_viet_nam(empty) is True
        assert doi_gio.gio_chuan("1970-06-15T07:30:00", empty, "nam") == "1970-06-15T06:30:00+07:00"

    assert doi_gio.gio_chuan("1942-12-31T16:30z", "Asia/Ho_Chi_Minh") == "1942-12-31T23:30:00+07:00"
    assert doi_gio.gio_chuan("1975-12-31T17:30z", "Asia/Ho_Chi_Minh") == "1976-01-01T00:30:00+07:00"
    assert doi_gio.gio_chuan("1970-06-15T00:30:00,123456z", "etc/gmt-8") == "1970-06-15T07:30:00.123456+07:00"
    assert doi_gio.gio_chuan("1970-06-15T00:30:00z", "Asia/Bangkok") == "1970-06-15T00:30:00z"

    for bad in ("1970-06-15T00:30:00zz", "1970-06-15T00:30:00 z", "1970-06-15z", "1970-06-15Z"):
        assert doi_gio._doc(bad) is None
        assert doi_gio.gio_chuan(bad, "Asia/Ho_Chi_Minh") == bad
