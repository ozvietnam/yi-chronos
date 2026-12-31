"""Kiểm thử chuẩn hóa Unicode NFD cho giới tính ở Chiếu Đởm Kinh Bắc Phái (Đợt 264)."""
from __future__ import annotations

import unicodedata

import pytest

from engine.tu_vi.chieu_dom_kinh_an_sao import an_dai_han_cdk, cast_chieu_dom_kinh
from engine.tu_vi.from_birth import cast_chieu_dom_from_birth

NFD_NU = unicodedata.normalize("NFD", "nữ")
NFC_NU = unicodedata.normalize("NFC", "nữ")
REV_NFD_NU = "nu\u0303\u031b"
assert NFD_NU != NFC_NU


def test_an_dai_han_cdk_nfd_nu_matches_nfc_not_nam() -> None:
    # Nhâm = âm theo quy ước CDK -> nữ đi thuận, nam đi nghịch
    nfc = an_dai_han_cdk("Tý", "Nhâm", NFC_NU)
    nfd = an_dai_han_cdk("Tý", "Nhâm", NFD_NU)
    rev = an_dai_han_cdk("Tý", "Nhâm", REV_NFD_NU)
    nam = an_dai_han_cdk("Tý", "Nhâm", "nam")
    assert nfd == nfc == rev
    assert nfd != nam
    assert an_dai_han_cdk("Tý", "Nhâm", "nu") == nfc
    assert an_dai_han_cdk("Tý", "Nhâm", "female") == nfc
    assert an_dai_han_cdk("Tý", "Nhâm", "MALE") == nam

    with pytest.raises(ValueError, match="gender must be"):
        an_dai_han_cdk("Tý", "Nhâm", "unknown")


def test_cast_chieu_dom_from_birth_nfd_nu_matches_nfc() -> None:
    nfc = cast_chieu_dom_from_birth(
        birth_datetime_local="1992-08-15T09:00:00", gender=NFC_NU
    )
    nfd = cast_chieu_dom_from_birth(
        birth_datetime_local="1992-08-15T09:00:00", gender=NFD_NU
    )
    nam = cast_chieu_dom_from_birth(
        birth_datetime_local="1992-08-15T09:00:00", gender="nam"
    )
    assert nfd["gender"] == "nữ"
    assert nfd["dai_han_cycles"] == nfc["dai_han_cycles"]
    assert nfd["dai_han_cycles"] != nam["dai_han_cycles"]


def test_cast_chieu_dom_kinh_stores_nfc_gender() -> None:
    res = cast_chieu_dom_kinh("Nhâm", "Thân", 7, "Tỵ", gender=NFD_NU)
    assert res["gender"] == NFC_NU
