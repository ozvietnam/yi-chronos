"""Kiểm định 2 ấn phẩm PDF A4 Wave 21 (`#779`, Đợt 265): Âm Phù Kinh & Westcott 1911."""
from __future__ import annotations

import re
from pathlib import Path

import fitz

from engine.yi_library.restored_books import render_restored_book_pdf

ROOT = Path(__file__).resolve().parents[2]
CASES = (
    (
        "kinh-dich-hoang-de-am-phu-kinh-giang-nghia-pd",
        "hoang-de-am-phu-kinh-giang-nghia-v1.0.pdf",
        10,
    ),
    (
        "tuong-so-huyen-vi-con-so-westcott-1911-pd",
        "huyen-vi-con-so-westcott-1911-v1.0.pdf",
        11,
    ),
)


def test_w21_two_pdfs_quality_and_library_api() -> None:
    for book_id, filename, expected_pages in CASES:
        pdf_path = ROOT / "data/published" / filename
        assert pdf_path.is_file(), filename
        size = pdf_path.stat().st_size
        assert 50_000 <= size <= 500_000, (filename, size)

        doc = fitz.open(str(pdf_path))
        try:
            assert len(doc) == expected_pages, (filename, len(doc))
            assert len(doc[-1].get_text().strip()) >= 400, f"Trang cuối thưa: {filename}"
            fonts = {f[3] for p in doc for f in p.get_fonts()}
            joined = "\n".join(p.get_text() for p in doc)
        finally:
            doc.close()

        font_blob = " ".join(fonts).lower()
        assert "be-vietnam-pro" in font_blob
        assert "lastresort" not in font_blob
        assert "times" not in font_blob
        assert "pingfang" not in font_blob
        assert not re.search(r"[\u3400-\u9fff]", joined), filename
        assert "\ufffd" not in joined
        assert " -> " not in joined and " <-> " not in joined
        assert "`PUBLIC-DOMAIN`" not in joined
        assert not re.search(r"iron\s*rule", joined, re.I)
        assert "engine/" not in joined

        pdf_bytes, out_name = render_restored_book_pdf(book_id)
        assert out_name.endswith(".pdf")
        assert pdf_bytes[:5] == b"%PDF-" and len(pdf_bytes) == size
