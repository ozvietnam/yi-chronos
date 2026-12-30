# -*- coding: utf-8 -*-
"""Kiểm thử tái lập Đợt 7 (TN23–TN25): Song Lá Giờ Dạ Tý, Định Giờ Sinh & Khung SPRT."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.tu_vi_lab.kiem_chung_dot_7 import (
    OUT_JSON,
    run_tn25_power_and_sprt,
    wilson_95_fail_closed,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_so_lieu_dot_7_json_exists_and_schema_complete():
    assert OUT_JSON.exists(), "Chưa sinh docs/nghien-cuu-tu-vi/so-lieu-dot-7.json"
    data = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    assert data["wave"] == "dot-7"
    assert data["experiments"] == ["TN23", "TN24", "TN25"]
    assert data["zero_pii"] is True
    assert data["zero_llm"] is True

    t23 = data["tn23_song_la_da_ty"]
    assert t23["total_cases"] == 730
    assert 0 <= t23["khong_can_phan_biet_count"] < t23["total_cases"]
    assert len(t23["monte_carlo_cham_diem"]) == 4
    # Khi sai số tăng (0.05 -> 0.35), tỷ lệ chọn đúng giảm và tỷ lệ chọn nhầm tăng đơn điệu
    mc = t23["monte_carlo_cham_diem"]
    assert mc[0]["correct_pct"] > mc[-1]["correct_pct"]
    assert mc[0]["wrong_pct"] < mc[-1]["wrong_pct"]

    t24 = data["tn24_tim_gio_blind_eval"]
    assert set(t24["modes"].keys()) == {"oracle_clean", "noisy_20pct", "abstaining_40pct", "adjacent_boundary"}
    for mode, stats in t24["modes"].items():
        assert stats["evaluated"] >= 80, mode
        assert 0.0 <= stats["ece"] <= 1.0
        assert 0.0 <= stats["brier_score"] <= 2.0
        assert stats["top1_recall_pct"] <= stats["top2_recall_pct"] <= stats["top3_recall_pct"]
    assert t24["modes"]["oracle_clean"]["top1_recall_pct"] > t24["modes"]["noisy_20pct"]["top1_recall_pct"]

    t25 = data["tn25_power_and_sprt"]
    assert t25["n_domains"] == 6
    assert abs(t25["alpha_bonferroni"] - 0.05 / 6.0) < 1e-5
    assert t25["sprt_wald"]["lower_accept_h0_llr"] < 0 < t25["sprt_wald"]["upper_reject_h0_llr"]
    assert len(t25["n_min_table"]) == 4
    # Hiệu ứng lớn hơn cần cỡ mẫu ít hơn
    assert t25["n_min_table"][0]["n_min_power_80"] > t25["n_min_table"][-1]["n_min_power_80"]


def test_wilson_95_fail_closed_when_sample_below_30():
    bad = wilson_95_fail_closed(5, 10)
    assert bad["ok"] is False and bad["error"] == "SAMPLE_SIZE_TOO_SMALL"
    good = wilson_95_fail_closed(20, 40)
    assert good["ok"] is True
    assert good["rate_pct"] == 50.0
    assert good["ci95_low_pct"] < 50.0 < good["ci95_high_pct"]


def test_tn25_deterministic_and_report_present():
    r1 = run_tn25_power_and_sprt()
    r2 = run_tn25_power_and_sprt()
    assert r1 == r2
    report = REPO_ROOT / "docs" / "nghien-cuu-tu-vi" / "07-DO-KIEM-THUC-NGHIEM-DINH-GIO-VA-DA-TY.md"
    assert report.exists()
    text = report.read_text(encoding="utf-8")
    assert "TN23" in text and "TN24" in text and "TN25" in text
    assert "Zero-PII" in text or "ẩn danh" in text
