"""Kiểm thử Cặp Hình Tượng Kép cho 11 khái niệm chu kỳ & Tuế–Vận (Đợt 320)."""

from __future__ import annotations

import re
import unicodedata

from engine.bat_tu.tue_van_plain import (
    TUE_VAN_PLAIN,
    _INDEX,
    tue_van_plain_pair,
)

_FEUDAL_RE = re.compile(
    r"\b(hoàng đế|vua chúa|quan lại|triều đình|thái giám|nô tì|quân thần|ấn triện|công khanh|hầu tước)\b",
    re.IGNORECASE,
)
_SCARY_OR_CURE_RE = re.compile(
    r"\b(yểu mệnh|chết yểu|đại phú|đại quý|tai họa chắc chắn|chết chóc|chữa khỏi|đặc trị|kê đơn)\b",
    re.IGNORECASE,
)
_MODERN_COPYRIGHT_RE = re.compile(
    r"\b(thiệu v[ĩỹ] hoa|đoàn kiến nghiệp|lý cư minh|vương đình chi|lâm thế đức|xuân cang|nguyễn văn mậu)\b",
    re.IGNORECASE,
)


def test_11_entries_unique_nfc_and_hygiene() -> None:
    assert len(TUE_VAN_PLAIN) == 11
    assert sum(1 for e in TUE_VAN_PLAIN.values() if e.group == "chu_ky") == 7
    assert sum(1 for e in TUE_VAN_PLAIN.values() if e.group == "quan_he") == 4

    for col in ("plain_label", "tuong_thien_nhien", "tuong_doi_song_hien_dai", "dieu_tiet"):
        vals = [getattr(e, col) for e in TUE_VAN_PLAIN.values()]
        assert len(set(vals)) == 11, col

    for e in TUE_VAN_PLAIN.values():
        prose = " | ".join([e.classical_name, e.plain_label, e.tuong_thien_nhien, e.tuong_doi_song_hien_dai, e.dieu_tiet])
        assert prose == unicodedata.normalize("NFC", prose), e.code
        assert not _FEUDAL_RE.search(prose), e.code
        assert not _SCARY_OR_CURE_RE.search(prose), e.code
        assert not _MODERN_COPYRIGHT_RE.search(prose), e.code


def test_calm_guardrails_whitespace_and_immutability() -> None:
    tvtl = tue_van_plain_pair(unicodedata.normalize("NFD", "  Tuế   vận   tịnh   lâm  "))
    assert tvtl is not None and tvtl["code"] == "tue_van_tinh_lam"
    assert "không phải điềm dữ" in tvtl["dieu_tiet"].lower()

    assert "không phải dấu hiệu bế tắc" in tue_van_plain_pair("Phục ngâm")["dieu_tiet"].lower()
    assert "không mặc định là xấu" in tue_van_plain_pair("Phản ngâm")["dieu_tiet"].lower()
    assert tue_van_plain_pair("hoà")["code"] == "hoa"
    assert tue_van_plain_pair("tương đồng")["code"] == "dong"

    for bad in ("", "   ", "khong_co", None, 42, True, [], {}):
        assert tue_van_plain_pair(bad) is None  # type: ignore[arg-type]

    for mapping in (TUE_VAN_PLAIN, _INDEX):
        try:
            mapping["extra"] = next(iter(mapping.values()))  # type: ignore[index]
            raise AssertionError("MappingProxyType phải bất biến")
        except TypeError:
            pass
