# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 255: định lượng thiên lệch 14 họ phổ biến Việt Nam trên bảng 1–9."""
from __future__ import annotations

import math

import pytest

from scripts.tu_vi_lab import kiem_dinh_bang_tan_suat_1_9 as base
from scripts.tu_vi_lab import kiem_dinh_ho_viet_nam_1_9 as mod


def test_nguyen_breakdown_exact_arithmetic() -> None:
    nb = mod.surname_digit_breakdown("Nguyễn")
    assert nb["folded"] == "NGUYEN"
    assert nb["length"] == 6
    # N=5, G=7, U=3, Y=7, E=5, N=5 -> 3×5, 2×7, 1×3
    assert nb["digits"] == [5, 7, 3, 7, 5, 5]
    assert nb["counts"]["5"] == 3
    assert nb["counts"]["7"] == 2
    assert nb["counts"]["3"] == 1
    assert nb["missing"] == [1, 2, 4, 6, 8, 9]


def test_weighted_surname_probs_and_guards() -> None:
    pn = mod.weighted_surname_digit_probs(mod.VN_TOP14_SURNAMES_NORTH, by_letter_mass=True)
    ps = mod.weighted_surname_digit_probs(mod.VN_TOP14_SURNAMES_SOUTH, by_letter_mass=True)
    assert math.isclose(sum(pn.values()), 1.0, abs_tol=1e-12)
    assert math.isclose(sum(ps.values()), 1.0, abs_tol=1e-12)
    # Họ Nguyễn chiếm 38,4% / 89,1% và có 3/6 chữ số 5, 2/6 chữ số 7 -> cả 5 và 7 tăng vọt.
    assert pn[5] > 0.30
    assert pn[7] > 0.18
    # Biến thể Nam: Huỳnh (H=8,U=3,Y=7,N=5,H=8) vs Hoàng (H=8,O=6,A=1,N=5,G=7) giữ nguyên 7, tăng 8/3, giảm 1/6.
    assert math.isclose(ps[7], pn[7], abs_tol=1e-12)
    assert ps[8] > pn[8]
    assert ps[6] < pn[6]

    p_unif = base.uniform_1_9_probs()
    pb = mod.blend_digit_probs(pn, p_unif, 0.5)
    assert math.isclose(sum(pb.values()), 1.0, abs_tol=1e-12)

    with pytest.raises(ValueError, match="không được rỗng"):
        mod.weighted_surname_digit_probs([])
    with pytest.raises(ValueError, match="không được âm"):
        mod.weighted_surname_digit_probs([("Nguyễn", -1.0)])
    with pytest.raises(ValueError, match="w_surname"):
        mod.blend_digit_probs(pn, p_unif, 1.5)


def test_build_surname_report_deterministic_and_markdown() -> None:
    r1 = mod.build_surname_report(length=15, trials=300, seed=101)
    r2 = mod.build_surname_report(length=15, trials=300, seed=101)
    assert r1 == r2
    assert math.isclose(r1["raw_coverage_percent"], 89.1, abs_tol=1e-9)
    assert r1["surname_only"]["north"]["tvd_vs_uniform_1_9"] > 0.28
    assert r1["surname_only"]["north"]["min_n_reject_uniform_1_9_alpha_05"] < 40
    md = mod.format_markdown(r1)
    assert "| 5 | ENW |" in md
    assert "Trộn `w=0,40`" in md
