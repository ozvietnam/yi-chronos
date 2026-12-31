# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Chuyên khảo 14 (TN34–TN35) — Giờ Mặt Trời Thật 2027 & lịch sử đổi giờ 1943–1975."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_14 import (
    run_tn34_true_solar_2027,
    run_tn35_doi_gio_1943_1975,
)

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-14.json"
_DOC = _ROOT / "docs/nghien-cuu-bat-tu/14-GIO-MAT-TROI-THAT-6-MOC-VA-LICH-SU-DOI-GIO-1943-1975.md"


def test_dot14_json_reproducible_and_invariants() -> None:
    saved = json.loads(_JSON.read_text(encoding="utf-8"))
    assert saved["zero_pii"] is True
    assert saved["zero_llm"] is True

    tn34 = run_tn34_true_solar_2027()
    tn35 = run_tn35_doi_gio_1943_1975()
    assert tn34 == saved["tn34_true_solar_2027"]
    assert tn35 == saved["tn35_doi_gio_1943_1975"]

    assert tn34["total_minutes"] == 365 * 1440
    assert len(tn34["sites"]) == 6
    assert all(s["minute_loop_cross_check_ok"] is True for s in tn34["sites"])
    assert all(s["lap_xuan_2027_flips_chi"] is False for s in tn34["sites"])
    assert tn34["eot_vs_noaa_max_abs_diff_min"] < 2.0

    assert tn35["n_days"] == 12053
    for region in ("bac", "nam"):
        counts = tn35[region]["offset_days"]
        assert sum(counts.values()) == 12053
        assert tn35[region]["affected_days"] == counts["1"] + counts["2"]
    assert tn35["nam"]["affected_days"] > tn35["bac"]["affected_days"]
    assert tn35["north_south_differ_days"] == 5915
    assert tn35["nam"]["tzdb_vs_book_differ_days"] == 636


def test_dot14_doc_matches_json_sha_and_key_figures() -> None:
    doc = _DOC.read_text(encoding="utf-8")
    sha = hashlib.sha256(_JSON.read_bytes()).hexdigest()
    assert sha in doc
    for token in (
        "525.600",
        "-14,60",
        "+16,45",
        "-14,08",
        "14,34%",
        "6,03%",
        "12.053",
        "79,90%",
        "40,66%",
        "30,82%",
        "16,12%",
        "5.915",
        "636",
    ):
        assert token in doc, token
