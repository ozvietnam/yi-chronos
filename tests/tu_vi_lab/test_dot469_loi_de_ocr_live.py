"""Hồi quy bắt lỗi thật trên kinhdich.online (1993-04-18T08:30 Nam): OCR 'văn niên' (12 dòng) & 'vợ chổng' (41 dòng)."""
from __future__ import annotations

import hashlib
import unicodedata

from engine.tinh_hoa.loi_de import de_doc, van_tay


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


def test_loi_de_van_nien_hoa_thuong_xuong_dong_va_giu_van_tay():
    assert de_doc("ĐẾN VĂN NIÊN MỚI ỔN.") == "ĐẾN VÃN NIÊN MỚI ỔN."
    assert de_doc("Văn Niên mới thuận lợi.") == "Vãn Niên mới thuận lợi."
    assert de_doc("đến văn\nniên mới mua được nhà.") == "Đến vãn niên mới mua được nhà."
    assert de_doc("đến văn   niên mới giàu có.") == "Đến vãn niên mới giàu có."
    assert de_doc("theo lịch văn niên năm nay") == "Theo lịch văn niên năm nay"

    raw = "Vậy mà văn niên thấy như bị ép buộc."
    expected_fp = hashlib.sha1(" ".join(unicodedata.normalize("NFC", raw).split()).encode()).hexdigest()[:10]
    assert van_tay(raw) == expected_fp
    assert "vãn niên" in de_doc(raw)
    assert de_doc(de_doc("VĂN\nNIÊN mới ổn.")) == de_doc("VĂN\nNIÊN mới ổn.")
