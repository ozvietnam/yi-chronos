# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Chuyên khảo 15 (TN36–TN37) — 51 kỳ Lập Xuân & 4 mùa Kepler."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from datetime import datetime, timedelta, timezone

import pytest

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_15 import (
    _noaa_eot_minutes,
    run_tn36_lap_xuan_51y,
    run_tn37_four_seasons_kepler,
)

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-15.json"
_DOC = _ROOT / "docs/nghien-cuu-bat-tu/15-LAP-XUAN-51-NAM-2000-2050-VA-4-MUA-KEPLER.md"


def test_dot15_json_reproducible_and_invariants() -> None:
    saved = json.loads(_JSON.read_text(encoding="utf-8"))
    assert saved["zero_pii"] is True
    assert saved["zero_llm"] is True

    tn36 = run_tn36_lap_xuan_51y()
    tn37 = run_tn37_four_seasons_kepler()
    assert tn36 == saved["tn36_lap_xuan_51y"]
    assert tn37 == saved["tn37_four_seasons_kepler"]

    assert (
        tn36["lap_xuan_before_tet_count"]
        + tn36["lap_xuan_same_day_tet_count"]
        + tn36["lap_xuan_after_tet_count"]
        == 51
    )
    assert tn36["any_site_chi_flip_years_count"] == 11
    assert tn36["noaa_vs_repo_chi_flip_count"] == 2
    by_key = {s["key"]: s for s in tn36["sites"]}
    assert by_key["da_nang"]["chi_flip_count"] == 0
    assert by_key["dien_bien"]["chi_flip_count"] == 10

    assert 365.24 < tn37["mean_tropical_year_days"] < 365.25
    assert tn37["summer_minus_winter_days"] > 5.3


def test_dot15_doc_matches_json_sha_and_key_figures() -> None:
    doc = _DOC.read_text(encoding="utf-8")
    sha = hashlib.sha256(_JSON.read_bytes()).hexdigest()
    assert sha in doc
    for token in (
        "49,02%",
        "19,61%",
        "15,69%",
        "11,76%",
        "9,80%",
        "0,00%",
        "1,96%",
        "2004",
        "2025",
        "2042",
        "94,0025",
        "88,6605",
        "365,2425",
        "5,3420",
        "+6,03%",
        "Spencer (1971) / NOAA",
        "Meeus",
        "13,711",
        "-13,8975",
        "-13,8516",
        "0/306",
        "2038",
    ):
        assert token in doc, token


def test_noaa_eot_requires_aware_datetime_and_converts_utc() -> None:
    dt_utc = datetime(2004, 2, 4, 11, 56, 12, tzinfo=timezone.utc)
    dt_vn = dt_utc.astimezone(timezone(timedelta(hours=7)))
    dt_cn = dt_utc.astimezone(timezone(timedelta(hours=8)))
    assert abs(_noaa_eot_minutes(dt_utc) - _noaa_eot_minutes(dt_vn)) < 1e-12
    assert abs(_noaa_eot_minutes(dt_utc) - _noaa_eot_minutes(dt_cn)) < 1e-12
    assert -13.62 < _noaa_eot_minutes(dt_utc) < -13.58
    with pytest.raises(ValueError, match="timezone-aware"):
        _noaa_eot_minutes(dt_vn.replace(tzinfo=None))
