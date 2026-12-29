# -*- coding: utf-8 -*-
"""Kiểm thử vá QA Ca 299: P1-03 (`YI_ZI_CONVENTION` ở `lich_conversion.py`) & P2-02 (đường dẫn động ở `analyzer.py`)."""
from __future__ import annotations

from pathlib import Path

from engine.tu_vi import analyzer
from engine.tu_vi.an_sao import BRANCHES_TVI
from engine.tu_vi.from_birth import cast_la_so_from_birth
from engine.yi_wiki.lich_conversion import SolarDateTime, solar_to_lunar


def test_p1_03_solar_to_lunar_respects_yi_zi_convention_and_override(monkeypatch):
    s = SolarDateTime(year=1988, month=6, day=5, hour=23, minute=30)

    monkeypatch.delenv("YI_ZI_CONVENTION", raising=False)
    l_default = solar_to_lunar(s)
    assert (l_default.lunar_month, l_default.lunar_day) == (4, 22)

    monkeypatch.setenv("YI_ZI_CONVENTION", "late")
    l_late = solar_to_lunar(s)
    assert (l_late.lunar_month, l_late.lunar_day) == (4, 21)

    # Tham số early_zi tường minh ghi đè biến môi trường
    assert solar_to_lunar(s, early_zi=True).lunar_day == 22
    assert solar_to_lunar(s, early_zi=False).lunar_day == 21


def test_p1_03_cast_la_so_from_birth_switches_with_yi_zi_convention(monkeypatch):
    monkeypatch.setenv("YI_ZI_CONVENTION", "early")
    ch_early = cast_la_so_from_birth(
        birth_datetime_local="1988-06-05T23:30:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    assert ch_early["lunar_day"] == 22
    assert BRANCHES_TVI[ch_early["chinh_tinh"]["Tử Vi"]] == "Mão"

    monkeypatch.setenv("YI_ZI_CONVENTION", "late")
    ch_late = cast_la_so_from_birth(
        birth_datetime_local="1988-06-05T23:30:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    assert ch_late["lunar_day"] == 21
    assert BRANCHES_TVI[ch_late["chinh_tinh"]["Tử Vi"]] == "Tuất"


def test_p2_02_analyzer_paths_are_repo_relative_and_no_hardcoded_users():
    repo_root = Path(__file__).resolve().parents[1]
    assert analyzer.CACHE_ROOT == repo_root / "data" / "yi_publishing" / "analysis_cache"
    assert analyzer.PHU_LAYER3_PATH == (
        repo_root / "data" / "yi_publishing" / "translations" / "tuvidauso-zh" / "_phu_thai_vi_layer3.json"
    )
    assert "/Users/" not in str(analyzer.CACHE_ROOT)
    assert "/Users/" not in str(analyzer.PHU_LAYER3_PATH)
