"""Kiểm thử giải nghĩa đời thường & Cặp Hình Tượng Kép cho 30/30 Nạp Âm (Đợt 298)."""

from __future__ import annotations

import re
import unicodedata

from engine.bat_tu.compatibility import NAP_AM_MAP, NAP_AM_NAMES
from engine.bat_tu.nap_am_plain import (
    NAP_AM_EPISTEMIC_NOTE,
    NAP_AM_PLAIN_BY_NAME,
    attach_nap_am_plain,
    nap_am_plain_pair,
)

_FEUDAL_RE = re.compile(
    r"\b(hoàng đế|vua chúa|quan lại|triều đình|thái giám|nô tì|quân thần|ấn triện|công khanh|hầu tước)\b",
    re.IGNORECASE,
)
_FORTUNE_RE = re.compile(
    r"\b(yểu mệnh|chết yểu|đại phú|đại quý|nghèo khổ|phát tài|phá sản|mệnh tốt|mệnh xấu)\b",
    re.IGNORECASE,
)


def test_nap_am_plain_covers_all_30_canonical_names_and_elements() -> None:
    expected: dict[str, str] = {}
    for pair, name in NAP_AM_NAMES.items():
        expected[name] = NAP_AM_MAP[pair]

    assert set(NAP_AM_PLAIN_BY_NAME.keys()) == set(expected.keys())
    assert len(NAP_AM_PLAIN_BY_NAME) == 30

    for col in ("plain_label", "tuong_thien_nhien", "tuong_doi_song_hien_dai", "dieu_tiet"):
        vals = [getattr(e, col) for e in NAP_AM_PLAIN_BY_NAME.values()]
        assert len(set(vals)) == 30, col

    for name, el in expected.items():
        e = NAP_AM_PLAIN_BY_NAME[name]
        assert e.element == el, (name, e.element, el)
        prose = " | ".join([e.plain_label, e.tuong_thien_nhien, e.tuong_doi_song_hien_dai, e.dieu_tiet])
        assert prose == unicodedata.normalize("NFC", prose), name
        assert not _FEUDAL_RE.search(prose), name
        assert not _FORTUNE_RE.search(prose), name


def test_lookup_normalizes_tone_nfd_and_carries_epistemic_note() -> None:
    res = nap_am_plain_pair(unicodedata.normalize("NFD", "  lư trung hoả  "))
    assert res is not None
    assert res["canonical_name"] == "Lư Trung Hỏa"
    assert res["epistemic_note"] == NAP_AM_EPISTEMIC_NOTE
    assert "trích thiên tủy" in res["epistemic_note"].lower()

    assert nap_am_plain_pair("đại hải thuỷ")["canonical_name"] == "Đại Hải Thủy"
    assert nap_am_plain_pair("Tùng Bá Mộc")["canonical_name"] == "Tùng Bách Mộc"
    assert nap_am_plain_pair("Kim Bạch Kim")["canonical_name"] == "Kim Bạc Kim"
    assert nap_am_plain_pair("Phú Đăng Hỏa")["canonical_name"] == "Phúc Đăng Hỏa"
    assert nap_am_plain_pair("Đại Trạch Thổ")["canonical_name"] == "Đại Dịch Thổ"
    assert nap_am_plain_pair("") is None
    assert nap_am_plain_pair("   ") is None
    assert nap_am_plain_pair("Không tồn tại") is None
    assert nap_am_plain_pair(None) is None
    assert nap_am_plain_pair(123) is None  # type: ignore[arg-type]


def test_attach_nap_am_plain_and_mapping_immutability() -> None:
    try:
        NAP_AM_PLAIN_BY_NAME["X"] = next(iter(NAP_AM_PLAIN_BY_NAME.values()))  # type: ignore[index]
        raise AssertionError("MappingProxyType must reject mutation")
    except TypeError:
        pass

    raw = {"element": "kim", "name": "Hải Trung Kim", "can_chi": "Giáp Tý"}
    out = attach_nap_am_plain(raw)
    assert out is not None
    assert "plain_vi" not in raw
    assert out["plain_vi"]["plain_label"] == "Nội lực ẩn sâu chờ mở"
    assert attach_nap_am_plain(None) is None
