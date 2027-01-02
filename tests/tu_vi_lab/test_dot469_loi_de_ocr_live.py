"""Hồi quy bắt lỗi thật trên kinhdich.online (1993-04-18T08:30 Nam): OCR 'văn niên' (12 dòng) & 'vợ chổng' (41 dòng)."""
from __future__ import annotations

from engine.tinh_hoa.loi_de import de_doc


def test_loi_de_sua_ocr_van_nien_va_vo_chong():
    s1 = "Thất Sát có Hỏa Tinh, Kình Dương đồng độ, chủ về đến trung niên hay văn niên mới mua được nhà."
    r1 = de_doc(s1)
    assert "vãn niên" in r1 and "văn niên" not in r1

    s2 = "Văn niên mới được thuận lợi."
    assert de_doc(s2).startswith("Vãn niên")

    s3 = "Nếu Thiên Cơ Hóa Kỵ thì vợ chổng vì tính cách không hợp."
    r3 = de_doc(s3)
    assert "vợ chồng" in r3 and "vợ chổng" not in r3

    s4 = "Vợ chổng cần lắng nghe."
    assert de_doc(s4).startswith("Vợ chồng")
