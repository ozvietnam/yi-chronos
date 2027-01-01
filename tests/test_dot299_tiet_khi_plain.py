"""Kiểm thử Cặp Hình Tượng Kép & nhịp sinh hoạt mùa cho 24/24 Tiết Khí (Đợt 299)."""

from __future__ import annotations

import math
import re
import unicodedata

from core.chronos import SOLAR_TERMS
from engine.bat_tu.tiet_khi_plain import (
    MEDICAL_DISCLAIMER_VI,
    TIET_KHI_PLAIN_BY_NAME,
    tiet_khi_for_longitude,
    tiet_khi_plain_pair,
)

_FEUDAL_RE = re.compile(
    r"\b(hoàng đế|vua chúa|quan lại|triều đình|thái giám|nô tì|quân thần|ấn triện|công khanh|hầu tước)\b",
    re.IGNORECASE,
)
_FORTUNE_OR_CURE_RE = re.compile(
    r"\b(yểu mệnh|chết yểu|đại phú|đại quý|nghèo khổ|phát tài|phá sản|chữa bệnh|trị dứt|khỏi hẳn|kê đơn)\b",
    re.IGNORECASE,
)


def test_tiet_khi_plain_matches_core_chronos_24_terms_and_unique() -> None:
    assert tuple(TIET_KHI_PLAIN_BY_NAME.keys()) == SOLAR_TERMS
    assert len(TIET_KHI_PLAIN_BY_NAME) == 24

    for col in ("tuong_thien_nhien", "tuong_doi_song_hien_dai", "nhip_sinh_hoat"):
        vals = [getattr(e, col) for e in TIET_KHI_PLAIN_BY_NAME.values()]
        assert len(set(vals)) == 24, col

    for i, term in enumerate(SOLAR_TERMS):
        e = TIET_KHI_PLAIN_BY_NAME[term]
        assert e.solar_longitude_deg == i * 15, term
        assert e.season in {"xuân", "hạ", "thu", "đông"}, term
        prose = " | ".join([e.tuong_thien_nhien, e.tuong_doi_song_hien_dai, e.nhip_sinh_hoat])
        assert prose == unicodedata.normalize("NFC", prose), term
        assert not _FEUDAL_RE.search(prose), term
        assert not _FORTUNE_OR_CURE_RE.search(prose), term


def test_lookup_tone_nfd_disclaimer_and_longitude() -> None:
    res = tiet_khi_plain_pair(unicodedata.normalize("NFD", "  vũ thuỷ  "))
    assert res is not None
    assert res["name_vi"] == "Vũ thủy"
    assert res["solar_longitude_deg"] == 330
    assert res["medical_disclaimer_vi"] == MEDICAL_DISCLAIMER_VI
    assert "không thay thế" in res["medical_disclaimer_vi"].lower()

    assert tiet_khi_for_longitude(315)["name_vi"] == "Lập xuân"
    assert tiet_khi_for_longitude(0)["name_vi"] == "Xuân phân"
    assert tiet_khi_for_longitude(720)["name_vi"] == "Xuân phân"
    assert tiet_khi_for_longitude(-15)["name_vi"] == "Kinh trập"
    assert tiet_khi_for_longitude(359.9)["name_vi"] == "Kinh trập"

    for bad in (None, True, False, math.nan, math.inf, -math.inf, 10**400, "315"):
        assert tiet_khi_for_longitude(bad) is None  # type: ignore[arg-type]

    for bad_name in ("", "   ", "Tiết không có", None, 123):
        assert tiet_khi_plain_pair(bad_name) is None  # type: ignore[arg-type]


def test_mapping_proxy_immutability() -> None:
    try:
        TIET_KHI_PLAIN_BY_NAME["X"] = next(iter(TIET_KHI_PLAIN_BY_NAME.values()))  # type: ignore[index]
        raise AssertionError("MappingProxyType must reject mutation")
    except TypeError:
        pass
