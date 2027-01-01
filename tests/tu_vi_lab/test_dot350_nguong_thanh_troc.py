"""Kiểm thử Đợt 350: tái lập tất định ngưỡng nền Phổ Thanh–Trọc Tử Vi (`0-LLM`, Zero-PII)."""
from __future__ import annotations

import pytest

from engine.tu_vi.holistic_verifier import verify_holistic_tu_vi_from_birth
from scripts.tu_vi_lab.tai_lap_nguong_thanh_troc import compute_population_baseline


def test_population_baseline_reproduces_calibrated_thresholds() -> None:
    stats = compute_population_baseline(n=400, seed=2027)
    ref = verify_holistic_tu_vi_from_birth(birth_datetime_local="1990-08-14T10:30", gender="nam")
    assert stats["n"] == 400
    assert stats["seed"] == 2027
    assert "default_none_for_cast_105.85E_display" in stats["longitude_assumption"]
    # Kiểm chứng các mốc 0.59 / 0.49 / 0.70 không bị lệch xa phân bố nền thực nghiệm
    assert stats["mean_thanh_ratio"] == pytest.approx(ref["thanh_troc"]["baseline_mean"], abs=0.03)
    assert stats["p25"] == pytest.approx(0.49, abs=0.035)
    assert stats["p75"] == pytest.approx(0.70, abs=0.035)
    assert 60.0 <= stats["counterbalance_pct"] <= 95.0
    # Tất định: cùng seed phải ra đúng cùng kết quả
    stats_again = compute_population_baseline(n=60, seed=123)
    stats_repeat = compute_population_baseline(n=60, seed=123)
    assert stats_again == stats_repeat
    with pytest.raises(ValueError, match="n >= 50"):
        compute_population_baseline(n=10)
