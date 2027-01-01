"""Kiểm thử Cặp Hình Tượng Kép cho 10 khái niệm Lục Thân & Bốn cung (Đợt 330)."""

from __future__ import annotations

import re
import unicodedata

from engine.bat_tu.luc_than_plain import LUC_THAN_PLAIN, _INDEX, luc_than_plain_pair

_FEUDAL_OR_SCARY_RE = re.compile(
    r"\b(hoàng đế|vua chúa|quan lại|triều đình|thái giám|nô tì|yểu mệnh|mồ côi|ly tán chắc chắn|khắc phu|khắc thê|sát phu|sát thê|chữa khỏi)\b",
    re.IGNORECASE,
)
_MODERN_COPYRIGHT_RE = re.compile(
    r"\b(thiệu v[ĩỹ] hoa|đoàn kiến nghiệp|lý cư minh|vương đình chi|lâm thế đức|xuân cang|nguyễn văn mậu)\b",
    re.IGNORECASE,
)


def test_10_entries_unique_nfc_and_hygiene() -> None:
    assert len(LUC_THAN_PLAIN) == 10
    assert sum(1 for e in LUC_THAN_PLAIN.values() if e.group == "quan_he") == 6
    assert sum(1 for e in LUC_THAN_PLAIN.values() if e.group == "bon_cung") == 4

    for col in ("plain_label", "tuong_thien_nhien", "tuong_doi_song_hien_dai", "dieu_tiet"):
        assert len({getattr(e, col) for e in LUC_THAN_PLAIN.values()}) == 10, col

    for e in LUC_THAN_PLAIN.values():
        prose = " | ".join([e.classical_name, e.plain_label, e.tuong_thien_nhien, e.tuong_doi_song_hien_dai, e.dieu_tiet])
        assert prose == unicodedata.normalize("NFC", prose), e.code
        assert not _FEUDAL_OR_SCARY_RE.search(prose), e.code
        assert not _MODERN_COPYRIGHT_RE.search(prose), e.code
        assert not e.tuong_thien_nhien.endswith("."), e.code
        assert not e.tuong_doi_song_hien_dai.endswith("."), e.code
        assert e.dieu_tiet.endswith("."), e.code


def test_gender_neutral_aliases_whitespace_and_immutability() -> None:
    assert luc_than_plain_pair("Vợ")["code"] == "ban_doi"
    assert luc_than_plain_pair("Chồng")["code"] == "ban_doi"
    assert luc_than_plain_pair("Con")["code"] == "con_cai"
    assert luc_than_plain_pair(unicodedata.normalize("NFD", "  Trụ   năm  "))["code"] == "tru_nam"

    for bad in ("", "   ", "khong_co", None, 42, True, [], {}):
        assert luc_than_plain_pair(bad) is None  # type: ignore[arg-type]

    for mapping in (LUC_THAN_PLAIN, _INDEX):
        try:
            mapping["extra"] = next(iter(mapping.values()))  # type: ignore[index]
            raise AssertionError("MappingProxyType phải bất biến")
        except TypeError:
            pass
