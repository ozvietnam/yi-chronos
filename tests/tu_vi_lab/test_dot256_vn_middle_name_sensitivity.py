# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 256: phân tích độ nhạy tên đệm truyền thống Việt Nam (Văn / Thị) trên bảng 1–9."""
from __future__ import annotations

import math

import pytest

from scripts.tu_vi_lab import kiem_dinh_bang_tan_suat_1_9 as base
from scripts.tu_vi_lab import kiem_dinh_ten_dem_viet_nam_1_9 as mod


def test_van_and_thi_exact_digit_breakdowns() -> None:
    # V=4, A=1, N=5 -> [4, 1, 5]; T=2, H=8, I=9 -> [2, 8, 9] (hai tập hoàn toàn rời nhau!)
    assert mod.VAN_PROBS[4] == pytest.approx(1 / 3)
    assert mod.VAN_PROBS[1] == pytest.approx(1 / 3)
    assert mod.VAN_PROBS[5] == pytest.approx(1 / 3)
    assert mod.THI_PROBS[2] == pytest.approx(1 / 3)
    assert mod.THI_PROBS[8] == pytest.approx(1 / 3)
    assert mod.THI_PROBS[9] == pytest.approx(1 / 3)
    # Giao của 2 tập chữ số bằng rỗng!
    for d in base.DIGITS:
        assert not (mod.VAN_PROBS[d] > 0 and mod.THI_PROBS[d] > 0)


def test_three_part_weights_and_guards() -> None:
    u9 = base.uniform_1_9_probs()
    p = mod.three_part_name_probs(u9, mod.VAN_PROBS, u9, w_surname=0.4, w_middle=0.25)
    assert math.isclose(sum(p.values()), 1.0, abs_tol=1e-12)
    with pytest.raises(ValueError, match="<= 1,0"):
        mod.three_part_name_probs(u9, mod.VAN_PROBS, u9, w_surname=0.7, w_middle=0.5)
    with pytest.raises(ValueError, match=">= 8,0"):
        mod.build_middle_name_report(total_letters_ref=6.0)


def test_middle_name_report_determinism_and_gender_divergence() -> None:
    r1 = mod.build_middle_name_report(mc_length=12, trials=300, seed=77)
    r2 = mod.build_middle_name_report(mc_length=12, trials=300, seed=77)
    assert r1 == r2
    ex = r1["extremes"]
    # Riêng khác biệt tên đệm Văn [4,1,5] vs Thị [2,8,9] đã tạo TVD >= 0,24 và N <= 70!
    assert ex["van_vs_thi"]["tvd"] >= 0.24
    assert ex["van_vs_thi"]["min_n_van_vs_thi_alpha_05"] <= 70
    # Cực Văn đẩy số 5 > 27% trong khi cực Thị đẩy số 2, 8, 9 cao hẳn hơn Văn.
    assert ex["male_van_100"]["digit_probs"]["5"] > 0.27
    for d in ("2", "8", "9"):
        assert ex["female_thi_100"]["digit_probs"][d] > ex["male_van_100"]["digit_probs"][d]
    md = mod.format_markdown(r1)
    assert "100% Văn" in md and "100% Thị" in md
