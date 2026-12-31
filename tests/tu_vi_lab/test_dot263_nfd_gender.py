"""Kiểm thử chuẩn hóa Unicode NFD cho giới tính ('nữ') ở Tử Vi & liên môn (Đợt 263)."""
from __future__ import annotations

import unicodedata

import pytest

from engine.cross_paradigm._common import norm_gender
from engine.cross_paradigm.service import _chart_of
from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu
from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.from_birth import cast_la_so_from_birth

NFD_NU = unicodedata.normalize("NFD", "nữ")
NFC_NU = unicodedata.normalize("NFC", "nữ")
assert NFD_NU != NFC_NU


def test_norm_gender_handles_nfd_and_aliases() -> None:
    assert norm_gender(NFD_NU) == "nữ"
    assert norm_gender("  " + NFD_NU.upper() + " ") == "nữ"
    assert norm_gender("nu") == "nữ"
    assert norm_gender("female") == "nữ"
    assert norm_gender("F") == "nữ"
    assert norm_gender("nam") == "nam"
    assert norm_gender("", default="nữ") == "nữ"
    assert norm_gender(None, default="nam") == "nam"


def test_cast_la_so_accepts_nfd_nu_and_matches_nfc() -> None:
    a = cast_la_so(lunar_month=4, lunar_day=12, hour_branch="Thìn",
                   year_stem="Canh", year_branch="Ngọ", gender=NFC_NU)
    b = cast_la_so(lunar_month=4, lunar_day=12, hour_branch="Thìn",
                   year_stem="Canh", year_branch="Ngọ", gender=NFD_NU)
    assert a["gender"] == b["gender"] == "nữ"
    assert a["dai_van"] == b["dai_van"]

    with pytest.raises(ValueError, match="gender must be"):
        cast_la_so(lunar_month=4, lunar_day=12, hour_branch="Thìn",
                   year_stem="Canh", year_branch="Ngọ", gender="unknown")


def test_cast_la_so_from_birth_nfd_nu_matches_nfc() -> None:
    la_nfc = cast_la_so_from_birth(
        birth_datetime_local="1992-08-15T09:00:00", gender=NFC_NU
    )
    la_nfd = cast_la_so_from_birth(
        birth_datetime_local="1992-08-15T09:00:00", gender=NFD_NU
    )
    assert la_nfd["gender"] == "nữ"
    assert la_nfd["dai_van"] == la_nfc["dai_van"]


def test_chart_of_normalizes_nu_and_nfd() -> None:
    for g in ("nu", NFD_NU, "female"):
        ch = _chart_of({
            "birth_datetime_local": "1992-08-15T09:00:00",
            "timezone": "Asia/Ho_Chi_Minh",
            "gender": g,
        })
        assert ch["bat_tu_state"] is not None
        assert ch["la_so"] is not None
        assert ch["la_so"]["gender"] == "nữ"


def test_trang_hoi_tu_nfd_nu_matches_nfc_not_nam() -> None:
    kwargs = {
        "birth_datetime_local": "1992-08-15T09:00:00",
        "timezone": "Asia/Ho_Chi_Minh",
        "as_of_datetime_local": "2026-12-31T12:00:00",
    }
    out_nfc = build_trang_hoi_tu(gender=NFC_NU, **kwargs)
    out_nfd = build_trang_hoi_tu(gender=NFD_NU, **kwargs)
    out_nam = build_trang_hoi_tu(gender="nam", **kwargs)
    assert out_nfd["snapshot_digest"] == out_nfc["snapshot_digest"]
    assert out_nfd["school_details"]["phong_thuy"] == out_nfc["school_details"]["phong_thuy"]
    assert out_nfd["school_details"]["phong_thuy"] != out_nam["school_details"]["phong_thuy"]
