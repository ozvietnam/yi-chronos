# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 246: bộ kiểm định toán học nền cho bảng tần suất 1–9 (thuần số học)."""
from __future__ import annotations

import math
from pathlib import Path

import pytest

from engine.than_so.name_calculator import letter_value
from scripts.tu_vi_lab import kiem_dinh_bang_tan_suat_1_9 as mod


def test_pythagorean_mapping_matches_engine_name_calculator() -> None:
    for ch in mod.ALPHABET:
        assert mod.PYTHAGOREAN_MAP[ch] == letter_value(ch, "pythagorean"), ch
    # 26 chữ cái: 1..8 mỗi số có 3 chữ, riêng 9 (I, R) chỉ có 2 chữ.
    for d in range(1, 9):
        assert len(mod.DIGIT_TO_LETTERS[d]) == 3
    assert mod.DIGIT_TO_LETTERS[9] == ("I", "R")


def test_uniform_az_26_bias_and_english_lewand_sum() -> None:
    u9 = mod.uniform_1_9_probs()
    u26 = mod.uniform_az_26_probs()
    en = mod.digit_probs_from_letters(mod.ENGLISH_LETTER_PERCENT_LEWAND)
    assert math.isclose(sum(u9.values()), 1.0, abs_tol=1e-12)
    assert math.isclose(sum(u26.values()), 1.0, abs_tol=1e-12)
    assert math.isclose(sum(en.values()), 1.0, abs_tol=1e-12)
    assert math.isclose(u26[9], 2.0 / 26.0, abs_tol=1e-12)
    assert math.isclose(u26[1], 3.0 / 26.0, abs_tol=1e-12)
    # Chữ E (12,70%) + N (6,75%) + W (2,36%) đẩy số 5 > 21% ở tiếng Anh.
    assert en[5] > 0.21
    assert en[5] > 1.85 * u9[5]
    # Chữ Q/Z/X hiếm nhưng H (6,09%) vẫn khiến số 8 thấp hơn 5 rõ rệt.
    assert en[8] < en[5]
    # Bác bỏ giả thuyết đều 1/9 rất nhanh với phân phối tiếng Anh.
    min_n = mod.min_sample_size_for_alpha_05(en, u9)
    assert min_n is not None and 50 <= min_n <= 150


def test_chi_square_p_value_matches_known_critical_values() -> None:
    # df = 8: P(chi2 >= 15.507313) = 0.05; P(chi2 >= 20.090235) = 0.01; P(chi2 >= 0) = 1.0
    assert math.isclose(mod.chi_square_p_value(0.0, 8), 1.0, abs_tol=1e-12)
    assert math.isclose(mod.chi_square_p_value(15.50731305586545, 8), 0.05, abs_tol=1e-6)
    assert math.isclose(mod.chi_square_p_value(20.090235029663233, 8), 0.01, abs_tol=1e-6)
    # Kiểm tra nhánh chuỗi Taylor (x < a + 1 = 5)
    assert 0.90 < mod.chi_square_p_value(3.0, 8) < 0.96

    u9 = mod.uniform_1_9_probs()
    flat_obs = {d: 100 for d in mod.DIGITS}
    res_flat = mod.chi_square_goodness_of_fit(flat_obs, u9)
    assert res_flat["chi2"] == 0.0
    assert res_flat["p_value"] == 1.0
    skewed_obs = {d: (200 if d == 5 else 88) for d in mod.DIGITS}
    res_skew = mod.chi_square_goodness_of_fit(skewed_obs, u9)
    assert res_skew["chi2"] > 100.0
    assert res_skew["p_value"] < 1e-12


def test_fold_ascii_letters_and_corpus_measurement(tmp_path: Path) -> None:
    assert mod.fold_ascii_letters("Đại Đồng — Hòa Bình 2027!") == "DAIDONGHOABINH"
    sample = tmp_path / "mau.md"
    sample.write_text(
        "```python\nXXXX YYYY ZZZZ\n```\n"
        "Nguồn `README.md` và https://example.com/zzzz.\n"
        "Kinh nghiệm cổ nhân và phép đối chiếu tần suất chữ cái tiếng Việt.\n",
        encoding="utf-8",
    )
    probs, count = mod.measure_vietnamese_corpus_letters([sample], strict_native_syllables=True)
    assert count > 25
    assert math.isclose(sum(probs.values()), 1.0, abs_tol=1e-12)
    # Đã lọc khối code, URL và chữ F/J/W/Z ngoại lai.
    for forbidden in ("F", "J", "W", "Z"):
        assert probs[forbidden] == 0.0


def test_build_baseline_report_on_repo_corpus_and_monte_carlo_determinism() -> None:
    r1 = mod.build_baseline_report(length=15, trials=400, seed=42)
    r2 = mod.build_baseline_report(length=15, trials=400, seed=42)
    assert r1 == r2
    assert r1["vi_corpus"]["files_count"] >= 70
    assert r1["vi_corpus"]["measured_letters"] > 100_000
    vi = r1["profiles"]["vietnamese_repo_corpus"]
    # Với văn bản tiếng Việt thật (170k+ chữ cái), số 5 (E, N, W) và số 3 (C, L, U)
    # vượt xa nền đều 1/9 trong khi số 4 (D, M, V) tụt dưới 8%.
    assert vi["tvd_vs_uniform_1_9"] > 0.10
    assert vi["digit_probs"]["5"] > 0.15
    assert vi["digit_probs"]["3"] > 0.14
    assert vi["digit_probs"]["4"] < 0.08
    assert vi["min_n_reject_uniform_1_9_alpha_05"] is not None
    assert vi["min_n_reject_uniform_1_9_alpha_05"] < 300
    en = r1["profiles"]["english_lewand_2000"]
    assert en["tvd_vs_uniform_1_9"] > 0.15
    assert en["min_n_reject_uniform_1_9_alpha_05"] < 100
    mc = vi["monte_carlo_naive_flags"]
    assert mc["p_at_least_one_missing"] > 0.50
    md = mod.format_markdown(r1)
    assert "| 5 | ENW |" in md
    assert "cỡ mẫu tối thiểu" in md


def test_edge_validation_guards_dot248() -> None:
    u9 = mod.uniform_1_9_probs()
    bad_obs = {d: (-1 if d == 1 else 10) for d in mod.DIGITS}
    with pytest.raises(ValueError, match="không được âm"):
        mod.chi_square_goodness_of_fit(bad_obs, u9)
    # Ca âm triệt tiêu dương (tổng = 0) vẫn phải báo đúng lỗi số âm.
    bad_cancel_obs = {d: (-10 if d == 1 else (10 if d == 2 else 0)) for d in mod.DIGITS}
    with pytest.raises(ValueError, match="không được âm"):
        mod.chi_square_goodness_of_fit(bad_cancel_obs, u9)

    q_zero = {d: (0.0 if d == 9 else 1.0 / 8.0) for d in mod.DIGITS}
    with pytest.raises(ValueError, match="D_KL"):
        mod.kl_divergence_nats(u9, q_zero)
    p_neg = {d: (-0.1 if d == 1 else 1.1 / 8.0) for d in mod.DIGITS}
    with pytest.raises(ValueError, match="không được âm"):
        mod.kl_divergence_nats(p_neg, u9)
    with pytest.raises(ValueError, match="không được âm"):
        mod.kl_divergence_nats(u9, p_neg)

    bad_neg_p = {d: (-0.1 if d == 1 else 1.1 / 8.0) for d in mod.DIGITS}
    with pytest.raises(ValueError, match="không được âm"):
        mod.simulate_naive_flag_rates(bad_neg_p, length=5, trials=10, seed=1)

    bad_sum_p = {d: 0.2 for d in mod.DIGITS}
    with pytest.raises(ValueError, match="Tổng digit_probs"):
        mod.simulate_naive_flag_rates(bad_sum_p, length=5, trials=10, seed=1)

    # Xác nhận mô hình tie-inclusive: tổng dominant_rate_by_digit > 1,0 do đồng hạng (1.765 ở seed=7).
    mc = mod.simulate_naive_flag_rates(u9, length=9, trials=200, seed=7)
    assert sum(mc["dominant_rate_by_digit"].values()) > 1.0
