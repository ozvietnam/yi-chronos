"""Kiểm chuẩn hóa Unicode NFD / 'Tị'→'Tỵ' / chữ hoa / khoảng trắng (Đợt 216)."""
from __future__ import annotations

import unicodedata

import pytest

from engine.bat_tu.do_vuong import hanh_nam_lenh_theo_ngay
from engine.bat_tu.nguyen_ly import can_gio_tu_ngay, can_thang_tu_nam, goc_can_tang
from engine.bat_tu.tue_van_paradigm import classify_van_tue
from engine.bat_tu.vi_du_trich_thien_tuy import chan_doan_la_co
from engine.ha_lac.nien_menh_dac_the import evaluate_dac_the, evaluate_nien_menh_vs_que_tien_thien


def _nfd(s: str) -> str:
    return unicodedata.normalize("NFD", s)


def test_nien_menh_dac_the_ti_nfd() -> None:
    ref_nm = evaluate_nien_menh_vs_que_tien_thien("Ất Tỵ", "Khảm")
    assert "_error" not in ref_nm
    assert evaluate_nien_menh_vs_que_tien_thien(f" {_nfd('Ất')}   tị ", f" {_nfd('Khảm')} ") == ref_nm

    ref_dt = evaluate_dac_the("Ất", "Ất Tỵ")
    assert "_error" not in ref_dt
    assert evaluate_dac_the(f" {_nfd('ất')} ", "Ất  Tị") == ref_dt


def test_do_vuong_hanh_nam_lenh_ti_nfd() -> None:
    assert hanh_nam_lenh_theo_ngay("Tị", None) == hanh_nam_lenh_theo_ngay("Tỵ", None)
    assert hanh_nam_lenh_theo_ngay(f" {_nfd('tị')} ", 10.0) == hanh_nam_lenh_theo_ngay("Tỵ", 10.0)


def test_nguyen_ly_ti_nfd() -> None:
    assert goc_can_tang("Tị") == goc_can_tang("Tỵ")
    assert goc_can_tang(f" {_nfd('Tỵ')} ") == goc_can_tang("Tỵ")
    assert can_thang_tu_nam(_nfd("Giáp"), " tị ") == can_thang_tu_nam("Giáp", "Tỵ")
    assert can_gio_tu_ngay(" giáp ", "Tị") == can_gio_tu_ngay("Giáp", "Tỵ")


def test_tue_van_paradigm_ti_nfd() -> None:
    ref = classify_van_tue("Ất", "Tỵ", "Canh", "Hợi")
    got = classify_van_tue(f" {_nfd('ất')} ", " tị ", " CANH ", f" {_nfd('Hợi')} ")
    assert got == ref
    types = {r["type"] for r in got["all_relations"]}
    assert "xung" in types
    assert "hoa" in types


def test_vi_du_trich_thien_tuy_chan_doan_ti_nfd() -> None:
    ref = chan_doan_la_co("Giáp Dần | Nhâm Thân | Quý Tỵ | Quý Hợi")
    got = chan_doan_la_co(f" {_nfd('giáp')} Dần | Nhâm Thân | Quý  tị | Quý {_nfd('Hợi')} ")
    assert got == ref
    with pytest.raises(ValueError):
        chan_doan_la_co("Giáp Dần | Nhâm Thân | Sai Tỵ | Quý Hợi")
