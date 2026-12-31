"""Kiểm chuẩn hóa Unicode NFD / chữ hoa / khoảng trắng cho tham số giới tính trong Bát Tự (Đợt 211)."""
from __future__ import annotations

import unicodedata

import pytest

from engine.bat_tu.cast import cast_bat_tu
from engine.bat_tu.di_biet_sach import di_biet_cua_la, dong_dang
from engine.bat_tu.hon_nhan import _count_partner_star, analyze_hon_nhan
from engine.bat_tu.khong_gio_sinh import danh_gia_khong_gio_sinh
from engine.bat_tu.luc_than import analyze_luc_than
from engine.bat_tu.so_doi_song import BoiCanh
from engine.bat_tu.than_sat import detect_than_sat


def _nfd(s: str) -> str:
    return unicodedata.normalize("NFD", s)


def _sample_state(gender: str = "nữ") -> dict:
    st = cast_bat_tu(birth_datetime_local="1995-07-15T10:00", gender="nữ")
    st["gender"] = gender
    return st


def test_so_doi_song_boi_canh_gender_nfd() -> None:
    for raw in ("nữ", _nfd("nữ"), " NỮ ", f"  {_nfd('Nữ')}  ", "Female", " F "):
        assert BoiCanh(_sample_state(raw)).gioi == "nữ"
    for raw in ("nam", _nfd("nam"), " Nam ", "MALE", None):
        assert BoiCanh(_sample_state(raw)).gioi == "nam"  # type: ignore[arg-type]


def test_hon_nhan_gender_nfd() -> None:
    ref_nu = analyze_hon_nhan(_sample_state("nữ"))
    for raw in (_nfd("nữ"), " NỮ ", "Female", " F "):
        got = analyze_hon_nhan(_sample_state(raw))
        assert got["gender"] == "nữ"
        assert got["partner_star"] == ref_nu["partner_star"]
        assert got["loi_sach"] == ref_nu["loi_sach"]

    pillars = _sample_state("nam")["tu_tru"]["pillars"]
    dm = pillars["day"]["stem"]
    assert _count_partner_star(pillars, dm, " Nam ") == _count_partner_star(pillars, dm, "nam")
    assert _count_partner_star(pillars, dm, _nfd("nam")) == _count_partner_star(pillars, dm, "nam")


def test_luc_than_gender_nfd() -> None:
    ref_nu = analyze_luc_than(_sample_state("nữ"))
    got_nu = analyze_luc_than(_sample_state(f" {_nfd('Nữ')} "))
    assert got_nu["gender"] == "nữ"
    assert got_nu["relations"] == ref_nu["relations"]

    ref_nam = analyze_luc_than(_sample_state("nam"))
    got_nam = analyze_luc_than(_sample_state(" Nam "))
    assert got_nam["gender"] == "nam"
    assert got_nam["relations"] == ref_nam["relations"]


def test_di_biet_sach_gender_nfd() -> None:
    pillars = _sample_state("nam")["tu_tru"]["pillars"]
    ref_nam = di_biet_cua_la(pillars, "nam")
    got_nam = di_biet_cua_la(pillars, f" {_nfd('Nam')} ")
    assert got_nam == ref_nam
    assert any(x["ma"] == "sao_con_la_nam" for x in got_nam)

    ref_nu = di_biet_cua_la(pillars, "nữ")
    assert di_biet_cua_la(pillars, _nfd("nữ")) == ref_nu
    assert not any(x["ma"] == "sao_con_la_nam" for x in ref_nu)
    assert dong_dang(f" {_nfd('Nữ')} ") == dong_dang("nữ")
    assert dong_dang(" Nam ") == dong_dang("nam")


def test_than_sat_gender_nfd() -> None:
    pillars = _sample_state("nữ")["tu_tru"]["pillars"]
    ref_nu = detect_than_sat(pillars, gender="nữ")
    got_nu = detect_than_sat(pillars, gender=f" {_nfd('Nữ')} ")
    assert got_nu == ref_nu

    ref_nam = detect_than_sat(pillars, gender="nam")
    got_nam = detect_than_sat(pillars, gender=" Nam ")
    assert got_nam == ref_nam


def test_khong_gio_sinh_gender_nfd() -> None:
    ref_nu = danh_gia_khong_gio_sinh("1995-07-15", gender="nữ", include_ha_lac=False)
    got_nu = danh_gia_khong_gio_sinh("1995-07-15", gender=f" {_nfd('Nữ')} ", include_ha_lac=False)
    assert got_nu == ref_nu
    for bad in (None, "", "   ", "khong_hop_le"):
        with pytest.raises(ValueError):
            danh_gia_khong_gio_sinh("1995-07-15", gender=bad, include_ha_lac=False)  # type: ignore[arg-type]
