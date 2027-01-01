"""Kiểm thử Cặp Hình Tượng Kép cho 10 Thập Thần & 10 Thiên Can (Đợt 307)."""

from __future__ import annotations

import re
import unicodedata

from engine.bat_tu.constants import HEAVENLY_STEMS
from engine.bat_tu.thap_than import thap_than_of
from engine.bat_tu.thap_than_plain import (
    THAP_THAN_PLAIN,
    THIEN_CAN_PLAIN,
    thap_than_plain_pair,
    thien_can_plain_pair,
)

_FEUDAL_RE = re.compile(
    r"\b(hoàng đế|vua chúa|quan lại|triều đình|thái giám|nô tì|quân thần|ấn triện|công khanh|hầu tước)\b",
    re.IGNORECASE,
)
_FORTUNE_RE = re.compile(
    r"\b(yểu mệnh|chết yểu|đại phú|đại quý|nghèo khổ|phát tài|phá sản|mệnh tốt|mệnh xấu)\b",
    re.IGNORECASE,
)


def test_thap_than_and_thien_can_exact_parity_and_unique() -> None:
    expected_tt = {thap_than_of("Giáp", s) for s in HEAVENLY_STEMS}
    assert set(THAP_THAN_PLAIN.keys()) == expected_tt
    assert len(THAP_THAN_PLAIN) == 10
    assert tuple(THIEN_CAN_PLAIN.keys()) == tuple(HEAVENLY_STEMS)
    assert len(THIEN_CAN_PLAIN) == 10

    for mapping in (THAP_THAN_PLAIN, THIEN_CAN_PLAIN):
        for col in ("plain_label", "tuong_thien_nhien", "tuong_doi_song_hien_dai", "dieu_tiet"):
            vals = [getattr(e, col) for e in mapping.values()]
            assert len(set(vals)) == 10, col
        for e in mapping.values():
            prose = " | ".join([e.plain_label, e.tuong_thien_nhien, e.tuong_doi_song_hien_dai, e.dieu_tiet])
            assert prose == unicodedata.normalize("NFC", prose), e.canonical_name
            assert not _FEUDAL_RE.search(prose), e.canonical_name
            assert not _FORTUNE_RE.search(prose), e.canonical_name


def test_aliases_nfd_invalid_inputs_and_immutability() -> None:
    assert thap_than_plain_pair("Tỉ Kiên")["canonical_name"] == "Tỷ Kiên"
    assert thap_than_plain_pair("Thiên Quan")["canonical_name"] == "Thất Sát"
    assert thap_than_plain_pair(unicodedata.normalize("NFD", "  kiêu thần  "))["canonical_name"] == "Thiên Ấn"
    assert thien_can_plain_pair(unicodedata.normalize("NFD", "  quý  "))["canonical_name"] == "Quý"

    for bad in ("", "   ", "Không có", None, 42, True):
        assert thap_than_plain_pair(bad) is None  # type: ignore[arg-type]
        assert thien_can_plain_pair(bad) is None  # type: ignore[arg-type]

    for mapping in (THAP_THAN_PLAIN, THIEN_CAN_PLAIN):
        try:
            mapping["X"] = next(iter(mapping.values()))  # type: ignore[index]
            raise AssertionError("MappingProxyType must reject mutation")
        except TypeError:
            pass
