"""Kiểm thử Cặp Hình Tượng Kép cho 4 vai trò & 5 phép cân bằng Dụng Thần (Đợt 319)."""

from __future__ import annotations

import re
import unicodedata

from engine.bat_tu.dung_than_plain import (
    DUNG_THAN_METHOD_PLAIN,
    DUNG_THAN_ROLE_PLAIN,
    dung_than_method_plain_pair,
    dung_than_role_plain_pair,
)

_FEUDAL_RE = re.compile(
    r"\b(hoàng đế|vua chúa|quan lại|triều đình|thái giám|nô tì|quân thần|ấn triện|công khanh|hầu tước)\b",
    re.IGNORECASE,
)
_SCARY_OR_CURE_RE = re.compile(
    r"\b(yểu mệnh|chết yểu|đại phú|đại quý|xui xẻo chắc chắn|chữa khỏi|đặc trị|kê đơn|bốc thuốc trị)\b",
    re.IGNORECASE,
)
_MODERN_COPYRIGHT_RE = re.compile(
    r"\b(thiệu v[ĩỹ] hoa|đoàn kiến nghiệp|lý cư minh|vương đình chi|lâm thế đức|xuân cang|nguyễn văn mậu)\b",
    re.IGNORECASE,
)


def test_counts_uniqueness_nfc_and_hygiene() -> None:
    assert len(DUNG_THAN_ROLE_PLAIN) == 4
    assert len(DUNG_THAN_METHOD_PLAIN) == 5

    for mapping, expected_len in ((DUNG_THAN_ROLE_PLAIN, 4), (DUNG_THAN_METHOD_PLAIN, 5)):
        for col in ("plain_label", "tuong_thien_nhien", "tuong_doi_song_hien_dai", "dieu_tiet"):
            vals = [getattr(e, col) for e in mapping.values()]
            assert len(set(vals)) == expected_len, col
        for e in mapping.values():
            prose = " | ".join([e.classical_name, e.plain_label, e.tuong_thien_nhien, e.tuong_doi_song_hien_dai, e.dieu_tiet])
            assert prose == unicodedata.normalize("NFC", prose), e.code
            assert not _FEUDAL_RE.search(prose), e.code
            assert not _SCARY_OR_CURE_RE.search(prose), e.code
            assert not _MODERN_COPYRIGHT_RE.search(prose), e.code


def test_lookup_variants_guardrails_and_immutability() -> None:
    assert dung_than_role_plain_pair("dung")["classical_name"] == "Dụng thần"
    assert dung_than_role_plain_pair(unicodedata.normalize("NFD", "  Hỷ thần  "))["code"] == "hy"
    ky = dung_than_role_plain_pair("Kỵ thần")
    assert ky is not None and "không phải xui xẻo" in ky["dieu_tiet"].lower()
    assert dung_than_role_plain_pair("nhàn")["code"] == "nhan"

    bd = dung_than_method_plain_pair("Bệnh Dược")
    assert bd is not None and "không liên quan chẩn đoán" in bd["dieu_tiet"].lower()
    assert dung_than_method_plain_pair("tòng")["code"] == "chuyen_vuong_tong"
    assert dung_than_method_plain_pair("thông quan")["code"] == "thong_quan"
    assert dung_than_method_plain_pair("điều hầu")["code"] == "dieu_hau"
    assert dung_than_method_plain_pair("phù ức")["code"] == "phu_uc"

    for bad in ("", "   ", "khong_co", None, 99, True):
        assert dung_than_role_plain_pair(bad) is None  # type: ignore[arg-type]
        assert dung_than_method_plain_pair(bad) is None  # type: ignore[arg-type]

    for mapping in (DUNG_THAN_ROLE_PLAIN, DUNG_THAN_METHOD_PLAIN):
        try:
            mapping["extra"] = next(iter(mapping.values()))  # type: ignore[index]
            raise AssertionError("MappingProxyType phải bất biến")
        except TypeError:
            pass
