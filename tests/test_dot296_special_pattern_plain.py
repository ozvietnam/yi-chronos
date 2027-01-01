"""Kiểm thử giải nghĩa đời thường & Cặp Hình Tượng Kép cho 13/13 cách đặc biệt (Đợt 296)."""

from __future__ import annotations

import re
import unicodedata

from engine.bat_tu.cach_cuc import TEN_CHUYEN_VUONG, VAN_HOA_KHI
from engine.bat_tu.special_pattern_plain import (
    SPECIAL_PATTERN_PLAIN,
    attach_special_pattern_plain,
    special_pattern_plain_pair,
)

_FEUDAL_RE = re.compile(
    r"\b(hoàng đế|vua chúa|quan lại|triều đình|thái giám|nô tì|quân thần|ấn triện|công khanh|hầu tước)\b",
    re.IGNORECASE,
)
_FORTUNE_RE = re.compile(
    r"\b(yểu mệnh|chết yểu|đại phú|đại quý|nghèo khổ|phát tài|phá sản|mệnh tốt|mệnh xấu)\b",
    re.IGNORECASE,
)


def test_special_patterns_match_backend_13_names_and_unique() -> None:
    expected = (
        {f"Cách {v.lower()} ({k} độc vượng)" for k, v in TEN_CHUYEN_VUONG.items()}
        | {f"Cách hoá {k}" for k in VAN_HOA_KHI.keys()}
        | {"Cách tòng tài", "Cách tòng sát", "Cách tòng nhi"}
    )
    assert set(SPECIAL_PATTERN_PLAIN.keys()) == expected
    assert len(SPECIAL_PATTERN_PLAIN) == 13

    for col in ("plain_label", "tuong_thien_nhien", "tuong_doi_song_hien_dai", "dieu_tiet"):
        vals = [getattr(e, col) for e in SPECIAL_PATTERN_PLAIN.values()]
        assert len(set(vals)) == 13, col

    for e in SPECIAL_PATTERN_PLAIN.values():
        prose = " | ".join([e.plain_label, e.tuong_thien_nhien, e.tuong_doi_song_hien_dai, e.dieu_tiet])
        assert prose == unicodedata.normalize("NFC", prose)
        assert not _FEUDAL_RE.search(prose), e.canonical_name
        assert not _FORTUNE_RE.search(prose), e.canonical_name


def test_lookup_normalizes_tone_placement_nfd_parens_and_invalid() -> None:
    # Hoán đổi dấu thanh hoá <-> hóa, thuỷ <-> thủy, có/không ngoặc đơn, NFD
    assert special_pattern_plain_pair("Cách hóa thủy")["canonical_name"] == "Cách hoá thủy"
    assert special_pattern_plain_pair(unicodedata.normalize("NFD", "  cách hoá thuỷ  "))["canonical_name"] == "Cách hoá thủy"
    assert special_pattern_plain_pair("Cách khúc trực")["canonical_name"] == "Cách khúc trực (mộc độc vượng)"
    assert special_pattern_plain_pair("Cách tòng sát")["group"] == "tong"

    assert special_pattern_plain_pair("") is None
    assert special_pattern_plain_pair("   ") is None
    assert special_pattern_plain_pair("Cách không tồn tại") is None
    assert special_pattern_plain_pair(None) is None
    assert special_pattern_plain_pair(42) is None  # type: ignore[arg-type]


def test_attach_special_pattern_plain_and_mapping_immutability() -> None:
    try:
        SPECIAL_PATTERN_PLAIN["X"] = next(iter(SPECIAL_PATTERN_PLAIN.values()))  # type: ignore[index]
        raise AssertionError("MappingProxyType must reject mutation")
    except TypeError:
        pass

    raw = {"pattern_type": "special", "name": "Cách nhuận hạ (thủy độc vượng)"}
    out = attach_special_pattern_plain(raw)
    assert out is not None
    assert "plain_vi" not in raw
    assert out["plain_vi"]["plain_label"] == "Thế dòng chảy linh hoạt"
    assert attach_special_pattern_plain(None) is None
