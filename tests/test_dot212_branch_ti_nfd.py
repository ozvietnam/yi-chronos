"""Kiểm chuẩn hóa địa chi 'Tị'→'Tỵ' / Unicode NFD / khoảng trắng / chữ hoa (Đợt 212)."""
from __future__ import annotations

import unicodedata

import pytest

from engine.bat_tu.dieu_hau_bang import tra_dieu_hau
from engine.bat_tu.lay_cung import cung_menh, nap_am, so_hoa_giap, thai_nguyen
from engine.bat_tu.truong_sinh import phase_of_branch
from engine.luc_hao.constants import void_branches_for_day_pillar
from engine.luc_hao.jingfang import shen_yao_position
from engine.luc_hao.than_sat import compute_than_sat


def _nfd(s: str) -> str:
    return unicodedata.normalize("NFD", s)


def test_luc_hao_void_branches_ti_nfd() -> None:
    # Ất Tỵ nằm trong tuần Giáp Thìn → Tuần Không chuẩn là Dần, Mão
    # (bảng cũ theo can Ất trả Ngọ, Mùi — sai!).
    ref = void_branches_for_day_pillar("Ất", "Tỵ")
    assert ref == ("Dần", "Mão")
    for s, b in ((_nfd("Ất"), "Tị"), (" ất ", f" {_nfd('Tỵ')} "), ("Ất", " tị ")):
        assert void_branches_for_day_pillar(s, b) == ref


def test_luc_hao_shen_yao_ti_nfd() -> None:
    ref = shen_yao_position("Tỵ")
    for raw in ("Tị", " tị ", _nfd("Tỵ"), f" {_nfd('tị')} "):
        assert shen_yao_position(raw) == ref
    with pytest.raises(KeyError):
        shen_yao_position("KhôngHợpLệ")


def test_luc_hao_than_sat_ti_nfd() -> None:
    lines = [
        {"line_position": 1, "branch": "Hợi"},
        {"line_position": 2, "branch": "Tị"},
        {"line_position": 3, "branch": "Mão"},
    ]
    ref = compute_than_sat("Giáp", "Tỵ", [
        {"line_position": 1, "branch": "Hợi"},
        {"line_position": 2, "branch": "Tỵ"},
        {"line_position": 3, "branch": "Mão"},
    ])
    got = compute_than_sat(f" {_nfd('Giáp')} ", " tị ", lines)
    assert got == ref
    assert any(s["key"] == "sao_ma_dich_ma" and s["target_branches"] == ["Hợi"] for s in got["sao"])


def test_bat_tu_dieu_hau_ti_nfd() -> None:
    ref = tra_dieu_hau("Giáp", "Tỵ")
    assert ref is not None
    assert ref["chi_thang"] == "Tỵ"
    for c, z in ((_nfd("Giáp"), "Tị"), (" giáp ", f" {_nfd('Tỵ')} "), ("giáp", " tị ")):
        assert tra_dieu_hau(c, z) == ref
    assert tra_dieu_hau("Giáp", "Sai") is None
    assert tra_dieu_hau(None, "Tỵ") is None  # type: ignore[arg-type]


def test_bat_tu_lay_cung_ti_nfd() -> None:
    assert so_hoa_giap("Ất", "Tị") == so_hoa_giap("Ất", "Tỵ")
    assert so_hoa_giap(_nfd("Đinh"), " tị ") == so_hoa_giap("Đinh", "Tỵ")
    with pytest.raises(ValueError):
        so_hoa_giap("Giáp", "Tị")  # Dương + Âm không phải hoa giáp
    assert nap_am("Ất", "Tị") == nap_am("Ất", "Tỵ")
    assert nap_am("Ất", "Tị")["chi"] == "Tỵ"
    assert thai_nguyen("Ất", "Tị") == thai_nguyen("Ất", "Tỵ")
    assert cung_menh("Tị", "Mùi", "Tân") == cung_menh("Tỵ", "Mùi", "Tân")
    assert cung_menh("Tỵ", _nfd("Mùi"), f" {_nfd('Tân')} ") == cung_menh("Tỵ", "Mùi", "Tân")


def test_bat_tu_truong_sinh_ti_nfd() -> None:
    ref = phase_of_branch("Canh", "Tỵ")
    assert ref == "Trường Sinh"
    for c, z in ((" canh ", "Tị"), (_nfd("Canh"), f" {_nfd('Tỵ')} "), ("CANH", " tị ")):
        assert phase_of_branch(c, z) == ref
    with pytest.raises(ValueError):
        phase_of_branch("Canh", "Sai")
    with pytest.raises(ValueError):
        phase_of_branch(None, "Tỵ")  # type: ignore[arg-type]
