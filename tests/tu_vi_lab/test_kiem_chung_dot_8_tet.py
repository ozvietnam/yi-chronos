# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 5 Đón Tết: nối mạch Đợt 8 (chu kỳ Meton 19 năm âm lịch & tài liệu 3 đợt mới)."""
from __future__ import annotations

from pathlib import Path

from scripts.tu_vi_lab.kiem_chung_dot_8_tet import scan_meton_19_years


def test_meton_19_years_2014_2032_exact_7_leap_years():
    res = scan_meton_19_years(2014, 2032)
    assert res["n_years"] == 19
    assert res["n_leap_years"] == 7, res["leap_years"]
    assert res["leap_years"]["2025"] == 6
    assert res["leap_years"]["2028"] == 5
    assert "2027" not in res["leap_years"]
    assert res["tet_dates"]["2027"] == "2027-02-06"


def test_roadmap_3_waves_after_tet_present():
    doc = Path(__file__).resolve().parents[2] / "docs" / "nghien-cuu-tu-vi" / "10-KE-HOACH-3-DOT-MOI-SAU-TET.md"
    assert doc.exists()
    txt = doc.read_text(encoding="utf-8")
    assert "Đợt 8" in txt and "Đợt 9" in txt and "Đợt 10" in txt
    assert "2027-01-01" in txt
