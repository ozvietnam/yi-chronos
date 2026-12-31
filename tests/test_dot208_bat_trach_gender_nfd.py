"""Kiểm thử Đợt 208: chuẩn hóa Unicode NFD/hoa/thường cho gender ở evaluate_bat_trach()."""

from __future__ import annotations

import unicodedata

import pytest

from engine.phong_thuy.bat_trach import evaluate_bat_trach


def test_evaluate_bat_trach_accepts_nfd_female_and_variants() -> None:
    """evaluate_bat_trach không ném ValueError khi gặp 'nữ' dạng NFD, chữ hoa hoặc khoảng trắng."""
    nfd_nu = unicodedata.normalize("NFD", "nữ")
    assert nfd_nu != "nữ"

    expected = evaluate_bat_trach(1990, "nữ", 180.0)
    for variant in (nfd_nu, f"  {nfd_nu.upper()}  ", "NỮ", "nu", "female", "f"):
        assert evaluate_bat_trach(1990, variant, 180.0) == expected

    # Đối chiếu balanced trên năm Trung Cung 5 (1990 nữ)
    expected_bal = evaluate_bat_trach(1990, "nữ", 180.0, trung_cung_mode="balanced")
    assert evaluate_bat_trach(1990, nfd_nu, 180.0, trung_cung_mode="balanced") == expected_bal

    with pytest.raises(ValueError):
        evaluate_bat_trach(1990, "", 180.0)
    with pytest.raises(ValueError):
        evaluate_bat_trach(1990, "không hợp lệ", 180.0)
