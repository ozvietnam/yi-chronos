# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 6 — Bảng Hạc Thần 60 Hoa Giáp chuẩn *Hiệp Kỷ Biện Phương Thư* (`0-LLM`, `ADR-0040`)."""
from __future__ import annotations

import pytest

from engine.phong_thuy.hac_than import (
    HAC_THAN_BY_VI,
    HAC_THAN_BY_ZH,
    JIAZI_60_ZH,
    hac_than_for_date,
    lookup_hac_than,
)


def test_full_60_jiazi_coverage_and_16_heaven_44_earth():
    assert len(HAC_THAN_BY_ZH) == 60
    assert len(HAC_THAN_BY_VI) == 60
    assert set(HAC_THAN_BY_ZH.keys()) == set(JIAZI_60_ZH)
    heaven_days = [e for e in HAC_THAN_BY_ZH.values() if e.in_heaven]
    earth_days = [e for e in HAC_THAN_BY_ZH.values() if not e.in_heaven]
    assert len(heaven_days) == 16
    assert len(earth_days) == 44


@pytest.mark.parametrize(
    ("pillar", "gua_zh", "direction_vi"),
    [
        ("庚申", "巽", "Đông Nam"),
        ("乙丑", "巽", "Đông Nam"),
        ("丙寅", "離", "Chính Nam"),
        ("庚午", "離", "Chính Nam"),
        ("辛未", "坤", "Tây Nam"),
        ("丙子", "坤", "Tây Nam"),
        ("丁丑", "兌", "Chính Tây"),
        ("辛巳", "兌", "Chính Tây"),
        ("壬午", "乾", "Tây Bắc"),
        ("丁亥", "乾", "Tây Bắc"),
        ("戊子", "坎", "Chính Bắc"),
        ("壬辰", "坎", "Chính Bắc"),
        ("癸巳", "天", "Tại thiên"),
        ("戊申", "天", "Tại thiên"),
        ("己酉", "艮", "Đông Bắc"),
        ("甲寅", "艮", "Đông Bắc"),
        ("乙卯", "震", "Chính Đông"),
        ("己未", "震", "Chính Đông"),
    ],
)
def test_all_9_classical_segment_boundaries(pillar: str, gua_zh: str, direction_vi: str):
    e = lookup_hac_than(pillar)
    assert e.gua_zh == gua_zh
    assert e.direction_vi == direction_vi
    assert lookup_hac_than(e.pillar_vi) == e


def test_tet_2027_mung_1_binh_thin_and_invalid_pillar():
    # Mùng 1 Tết Đinh Mùi 2027-02-06 là ngày Bính Thìn (nằm trong 乙卯..己未 -> Chính Đông / 震)
    res = hac_than_for_date("2027-02-06")
    assert res["day_pillar_vi"] == "Bính Thìn"
    assert res["day_pillar_zh"] == "丙辰"
    assert res["hac_than"]["gua_zh"] == "震"
    assert res["hac_than"]["direction_vi"] == "Chính Đông"
    assert res["hac_than"]["in_heaven"] is False
    assert res["license_scope"] == "PUBLIC-DOMAIN"

    with pytest.raises(ValueError):
        lookup_hac_than("Giáp Sửu")  # Can dương không đi với chi âm


def test_kinqimen_crane_god_matches_60_of_60_after_fix():
    from engine.ky_mon.cast import cast
    from engine.ky_mon.vendored.kinqimen import kinqimen

    cg = kinqimen.Qimen(2027, 2, 6, 8, 0).crane_god()
    assert len(cg) == 60
    for zh, entry in HAC_THAN_BY_ZH.items():
        assert cg[zh] == entry.gua_zh, f"Lệch {zh}: {cg[zh]} != {entry.gua_zh}"
    gpan = cast(2027, 2, 6, 8, 0, method="gpan")
    assert gpan["hac_than"] == "震"


def test_in_heaven_date_timezone_normalization_and_datetime_rejected():
    from datetime import datetime
    from zoneinfo import ZoneInfoNotFoundError

    # 2027-02-06 (Bính Thìn, idx 52) + 37 ngày = 2027-03-15 (Quý Tỵ, idx 29 -> tại thiên 16 ngày)
    heaven = hac_than_for_date("2027-03-15")
    assert heaven["day_pillar_zh"] == "癸巳"
    assert heaven["hac_than"]["in_heaven"] is True
    assert heaven["hac_than"]["segment_days"] == 16
    assert heaven["hac_than"]["segment_start_vi"] == "Quý Tỵ"
    assert heaven["hac_than"]["segment_end_vi"] == "Mậu Thân"

    # Chuẩn hoá múi giờ ADR-0040 & từ chối múi sai / datetime
    norm = hac_than_for_date("2027-02-06", timezone="Etc/GMT-8")
    assert norm["timezone"] == "Asia/Ho_Chi_Minh"
    with pytest.raises((ZoneInfoNotFoundError, ValueError, KeyError)):
        hac_than_for_date("2027-02-06", timezone="Invalid/Zone")
    with pytest.raises(ValueError):
        hac_than_for_date(datetime(2027, 2, 6, 23, 30))
