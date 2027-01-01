"""Kiểm thử khóa hồi quy Đợt 215:
- Mục 10 trong 00-TONG-MUC-LUC-30-DOT.md khớp đúng mốc 209 PR, 79 chuyên khảo (01..79),
  đủ 26 PR mới (#702..#789) và đủ 20 tệp PDF A4 mới (cập nhật 366 trang, 8.480.535 B sau #856/#881/#883) tồn tại thật.
"""
from __future__ import annotations

from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "docs/nghien-cuu-tu-vi"
PUB_DIR = ROOT / "data/published"
INDEX = DOC_DIR / "00-TONG-MUC-LUC-30-DOT.md"


def test_dot215_index_209_prs_and_20_new_pdfs() -> None:
    text = INDEX.read_text(encoding="utf-8")
    assert "## 9. Mốc `183` PR & `79` Chuyên Khảo Đã Gộp" in text
    assert "## 10. Mốc `209` PR, `79` Chuyên Khảo & `20` Ấn Phẩm PDF A4 Mới Đã Gộp" in text

    prs_26 = (
        "#702", "#705", "#712", "#713", "#715", "#720", "#725", "#730", "#734", "#739",
        "#742", "#744", "#746", "#749", "#753", "#754", "#755", "#756", "#760", "#762",
        "#770", "#772", "#773", "#776", "#777", "#789",
    )
    assert len(prs_26) == 26
    for pr_tag in prs_26:
        assert pr_tag in text, f"Thiếu PR {pr_tag} trong Tổng Mục Lục"

    pdfs_20 = (
        "tu-vi-thuc-chung-tong-hop-v2.0.pdf",
        "tu-vi-truong-qua-tinh-tong-v1.0.pdf",
        "tu-vi-tinh-hoc-dai-thanh-quyen-1-3-v1.0.pdf",
        "tu-vi-tinh-hoc-dai-thanh-quyen-4-10-v1.0.pdf",
        "cach-cuc-toan-thu-q1-v1.0.pdf",
        "chieu-dom-nhap-cot-q4-v1.0.pdf",
        "so-tay-phep-an-tu-vi-v1.0.pdf",
        "toan-thu-q4-phu-thi-v1.0.pdf",
        "kinh-dich-thuyet-van-giai-tu-v1.0.pdf",
        "kinh-dich-kinh-truyen-thich-tu-v1.0.pdf",
        "thai-at-kim-kinh-thuc-kinh-v1.0.pdf",
        "luc-nham-chi-nam-dai-toan-v1.0.pdf",
        "hoang-cuc-kinh-the-quan-vat-v1.0.pdf",
        "chu-dich-tham-dong-khe-v1.0.pdf",
        "thai-huyen-kinh-81-thu-v1.0.pdf",
        "tiem-hu-phat-vi-luan-v1.0.pdf",
        "kinh-thi-dich-truyen-bat-cung-v1.0.pdf",
        "chu-dich-luoc-le-vuong-bat-v1.0.pdf",
        "tieu-thi-dich-lam-v1.0.pdf",
        "linh-ky-kinh-125-que-v1.0.pdf",
    )
    assert len(pdfs_20) == 20
    total_pages = 0
    total_bytes = 0
    for fn in pdfs_20:
        assert fn in text, f"Thiếu PDF {fn} trong Tổng Mục Lục"
        p = PUB_DIR / fn
        assert p.is_file(), fn
        total_bytes += p.stat().st_size
        total_pages += len(fitz.open(p))
    assert total_pages == 367
    assert total_bytes == 8469068
