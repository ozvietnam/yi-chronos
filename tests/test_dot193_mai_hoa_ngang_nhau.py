"""Kiểm thử Đợt 193: vá lỗi sót 8/14 quẻ thuần trong la_que_ngang_nhau()."""

from __future__ import annotations

import unicodedata

from core.hexagram import get_hexagram_by_binary
from engine.mai_hoa.the_dung_van_phuong import (
    QUE_NGANG_NHAU,
    QUE_NGU_HANH,
    la_que_ngang_nhau,
)

_TRI_NAME = {
    "111": "Càn",
    "011": "Đoài",
    "101": "Ly",
    "001": "Chấn",
    "110": "Tốn",
    "010": "Khảm",
    "100": "Cấn",
    "000": "Khôn",
}


def test_la_que_ngang_nhau_exact_64_hexagrams() -> None:
    """Đảm bảo khớp đúng 14/14 dương và 50/50 âm trên toàn bộ 64 tên ngắn của core.hexagram."""
    assert len(QUE_NGANG_NHAU) == 14
    assert "Bác" in QUE_NGANG_NHAU and "Bốc" not in QUE_NGANG_NHAU

    matched = []
    expected = []
    for i in range(64):
        b = format(i, "06b")
        h = get_hexagram_by_binary(b)
        same_elem = QUE_NGU_HANH[_TRI_NAME[b[:3]]] == QUE_NGU_HANH[_TRI_NAME[b[3:]]]
        got = la_que_ngang_nhau(h.name_vi)
        if same_elem:
            expected.append((b, h.name_vi))
        if got:
            matched.append((b, h.name_vi))

    assert len(expected) == 14
    assert matched == expected


def test_la_que_ngang_nhau_variants_and_unicode_nfc_nfd() -> None:
    """Hỗ trợ tên đầy đủ, 'Thuần ...', tiền tố 'Quẻ ', chữ hoa/thường và Unicode NFD."""
    positives = [
        "Càn vi Thiên",
        "Kiền vi Thiên",
        "Càn",
        "Kiền",
        "Tập Khảm",
        "Thuần Càn",
        "Thuần Kiền",
        "Thuần Khôn",
        "Quẻ Khôn",
        "  quẻ tập khảm  ",
        "Thiên Trạch Lý",
        "Trạch Thiên Quải",
        "Địa Sơn Khiêm",
        "Sơn Địa Bác",
        "Lôi Phong Hằng",
        "Phong Lôi Ích",
        unicodedata.normalize("NFD", "Bác"),
        unicodedata.normalize("NFD", "Khôn"),
        unicodedata.normalize("NFD", "Quẻ Đoài"),
    ]
    for label in positives:
        assert la_que_ngang_nhau(label) is True, f"Mong đợi True cho {label!r}"


def test_la_que_ngang_nhau_no_substring_false_positives() -> None:
    """Không bắt nhầm chuỗi con trong từ khác hay chuỗi rỗng."""
    negatives = [
        "",
        "   ",
        "Lý do",
        "Bác bỏ",
        "Ích lợi",
        "Hằng ngày",
        "Khiêm tốn",
        "Bốc",
        "Ký Tế",
        "Thủy Hỏa Ký Tế",
        "Địa Thiên Thái",
        "Khảm Hỏa",
    ]
    for label in negatives:
        assert la_que_ngang_nhau(label) is False, f"Mong đợi False cho {label!r}"
