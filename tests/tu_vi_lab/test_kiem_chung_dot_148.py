"""Kiểm thử tái lập Đợt 148 (Chuyên khảo 64): interpretation, cung_reading và deep_cung."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-148-interpretation-cung-reading.json"
DOC_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "64-KIEM-TOAN-INTERPRETATION-CUNG-READING-VA-DEEP-CUNG.md"


def test_dot_148_json_invariants() -> None:
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    it = d["interpretation"]
    assert it["total_charts"] == 518400
    # Nhánh challenging_le_m5 (total_score <= -5) là mã chết: min = -3
    assert it["total_score_min"] == -3
    assert it["total_score_max"] == 49
    assert "challenging_le_m5" not in it["verdict_counts"]
    assert it["verdict_counts"]["favorable_ge_5"]["count"] == 442368
    assert it["verdict_counts"]["mixed_m4_to_4"]["count"] == 76032
    assert sum(v["count"] for v in it["verdict_counts"].values()) == 518400
    assert sum(it["total_score_dist"].values()) == 518400
    assert sum(v["count"] for v in it["palace_tag_counts"].values()) == 518400 * 12

    # 5/10 thiên can đánh rơi Tứ Hóa vào phụ tinh (50% toàn bộ lá số)
    assert len(it["dropped_tu_hoa_by_stem"]) == 5
    assert it["dropped_tu_hoa_charts"]["any_hoa_dropped"]["count"] == 259200
    assert it["dropped_tu_hoa_charts"]["hoa_khoa_dropped"]["count"] == 207360
    assert it["dropped_tu_hoa_charts"]["hoa_ky_dropped"]["count"] == 103680

    # Bảng điểm 168 ô mặc định của Tân Biên bị lệch dương mạnh
    asym = it["mvh_168_asymmetry"]
    assert sum(asym["level_counts"].values()) == 168
    assert asym["sum_168"] == 246
    assert asym["expected_14_stars_uniform"] == 20.5

    dc = d["deep_cung_filters"]
    assert dc["uses_cau_sach_NANG"] is True
    assert dc["uses_bien_tap_NANG_LOI"] is True
    assert dc["refund_on_short_or_error"] is True


def test_dot_148_monograph_exists_and_clean() -> None:
    text = DOC_PATH.read_text(encoding="utf-8")
    for token in ("442.368", "85,3333%", "76.032", "23,3933", "259.200", "207.360", "103.680", "246", "20,5"):
        assert token in text
    assert "/Users/" not in text
