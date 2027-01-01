"""Kiểm thử Cặp Hình Tượng Kép & nhịp đồng hồ 24h cho 12/12 Địa Chi giờ sinh (Đợt 300)."""

from __future__ import annotations

import re
import unicodedata

from engine.bat_tu.chi_gio_plain import (
    CHI_GIO_PLAIN_BY_BRANCH,
    MEDICAL_DISCLAIMER_VI,
    chi_gio_for_hour,
    chi_gio_plain_pair,
)
from engine.bat_tu.constants import EARTHLY_BRANCHES

_FEUDAL_RE = re.compile(
    r"\b(hoàng đế|vua chúa|quan lại|triều đình|thái giám|nô tì|quân thần|ấn triện|công khanh|hầu tước)\b",
    re.IGNORECASE,
)
_FORTUNE_OR_CURE_RE = re.compile(
    r"\b(yểu mệnh|chết yểu|đại phú|đại quý|nghèo khổ|phát tài|phá sản|chữa bệnh|trị dứt|khỏi hẳn|kê đơn)\b",
    re.IGNORECASE,
)


def test_chi_gio_plain_matches_12_earthly_branches_and_unique() -> None:
    assert tuple(CHI_GIO_PLAIN_BY_BRANCH.keys()) == tuple(EARTHLY_BRANCHES)
    assert len(CHI_GIO_PLAIN_BY_BRANCH) == 12

    for col in ("clock_range", "tuong_thien_nhien", "tuong_doi_song_hien_dai", "nhip_dieu_tiet"):
        vals = [getattr(e, col) for e in CHI_GIO_PLAIN_BY_BRANCH.values()]
        assert len(set(vals)) == 12, col

    for e in CHI_GIO_PLAIN_BY_BRANCH.values():
        prose = " | ".join([e.tuong_thien_nhien, e.tuong_doi_song_hien_dai, e.nhip_dieu_tiet])
        assert prose == unicodedata.normalize("NFC", prose), e.branch
        assert not _FEUDAL_RE.search(prose), e.branch
        assert not _FORTUNE_OR_CURE_RE.search(prose), e.branch


def test_chi_gio_lookup_hour_mapping_aliases_and_immutability() -> None:
    # Biên nửa đêm Tý (23 và 0), biên từng khung giờ
    assert chi_gio_for_hour(23)["branch"] == "Tý"
    assert chi_gio_for_hour(0)["branch"] == "Tý"
    assert chi_gio_for_hour(1)["branch"] == "Sửu"
    assert chi_gio_for_hour(11)["branch"] == "Ngọ"
    assert chi_gio_for_hour(22)["branch"] == "Hợi"
    assert chi_gio_for_hour(9)["medical_disclaimer_vi"] == MEDICAL_DISCLAIMER_VI
    assert "không thay thế" in chi_gio_for_hour(9)["medical_disclaimer_vi"].lower()

    # Tị <-> Tỵ và NFD
    assert chi_gio_plain_pair("Tị")["branch"] == "Tỵ"
    assert chi_gio_plain_pair(unicodedata.normalize("NFD", "  ngọ  "))["branch"] == "Ngọ"

    for bad_h in (-1, 24, 100, True, False, 10.5, "10", None):
        assert chi_gio_for_hour(bad_h) is None  # type: ignore[arg-type]

    for bad_b in ("", "   ", "Không có", None, 7):
        assert chi_gio_plain_pair(bad_b) is None  # type: ignore[arg-type]

    try:
        CHI_GIO_PLAIN_BY_BRANCH["X"] = next(iter(CHI_GIO_PLAIN_BY_BRANCH.values()))  # type: ignore[index]
        raise AssertionError("MappingProxyType must reject mutation")
    except TypeError:
        pass
