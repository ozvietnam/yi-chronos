# -*- coding: utf-8 -*-
"""Kiểm thử thực chứng Đợt 227: lùi giờ 1943–1975 (ADR-0040) trên lịch ngày và Bát Tự đặt tên."""
from __future__ import annotations

from engine.bat_tu.tu_tru import extract_tu_tru
from engine.yi_wiki.auspicious_day import analyze_full


def test_auspicious_day_flips_tet_1970_with_southern_timezone() -> None:
    r_hcm = analyze_full("1970-02-05T23:30:00", 2027, 2, timezone="Asia/Ho_Chi_Minh")
    r_g8 = analyze_full("1970-02-05T23:30:00", 2027, 2, timezone="Etc/GMT-8")

    assert f'{r_hcm["tuoi"]["can"]} {r_hcm["tuoi"]["chi"]}' == "Canh Tuất"
    assert r_hcm["tuoi"]["nam_am_lich"] == 1970
    assert f'{r_g8["tuoi"]["can"]} {r_g8["tuoi"]["chi"]}' == "Kỷ Dậu"
    assert r_g8["tuoi"]["nam_am_lich"] == 1969
    assert r_hcm["tuoi"]["ngay_ky"] != r_g8["tuoi"]["ngay_ky"]

    diff_days = sum(
        1 for a, b in zip(r_hcm["cac_ngay"], r_g8["cac_ngay"]) if a["ky_tuoi"] != b["ky_tuoi"]
    )
    assert diff_days == 2


def test_extract_tu_tru_flips_hour_branch_with_southern_timezone() -> None:
    p_hcm = extract_tu_tru("1970-06-15T01:30:00", "Asia/Ho_Chi_Minh")
    p_g8 = extract_tu_tru("1970-06-15T01:30:00", "Etc/GMT-8")

    assert p_hcm["pillars"]["hour"]["branch"] == "Sửu"
    assert p_g8["pillars"]["hour"]["branch"] == "Tý"
