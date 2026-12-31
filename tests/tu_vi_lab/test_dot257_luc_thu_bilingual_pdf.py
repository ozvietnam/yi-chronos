"""Kiểm định ấn bản song ngữ Hán–Việt `tu-dien-luc-thu-hu-tu-song-ngu-v1.0.pdf` (Đợt 257)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]
PDF_PATH = ROOT / "data/published/tu-dien-luc-thu-hu-tu-song-ngu-v1.0.pdf"
PACK_PATH = ROOT / "engine/yi_wiki/packs/pack_tu_dien_luc_thu_hu_tu.json"


def test_luc_thu_bilingual_pdf_complete_and_clean() -> None:
    assert PDF_PATH.is_file(), f"Thiếu PDF: {PDF_PATH}"
    size = PDF_PATH.stat().st_size
    assert 3_000_000 <= size <= 8_000_000, f"Kích thước bất thường: {size}"

    pack = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    assert pack["source_license_spdx"] == "PUBLIC-DOMAIN"

    doc = fitz.open(str(PDF_PATH))
    try:
        assert len(doc) >= 120
        fonts: set[str] = set()
        pages_text: list[str] = []
        for page in doc:
            for f in page.get_fonts():
                fonts.add(f[3])
            pages_text.append(page.get_text())
    finally:
        doc.close()

    joined = "\n".join(pages_text)
    font_blob = " ".join(fonts).lower()
    assert "lastresort" not in font_blob
    assert "times" not in font_blob
    assert "pingfang" not in font_blob
    assert "be-vietnam-pro" in font_blob
    assert "kaiti" in font_blob
    assert "plangothic" in font_blob

    # Đủ 36 hư tự và đủ 2.948 chữ Hán cổ (gồm cả 3 chữ hiếm Extension B/D & 㫃)
    for p in pack["particles_ast"]:
        assert p["token"] in joined, f"Thiếu hư tự: {p['token']}"
    missing_chars = [c["char"] for c in pack["characters"] if c["char"] not in joined]
    assert not missing_chars, f"Thiếu chữ: {missing_chars[:10]}"
    for rare in ("㫃", "𡭴", "𫓩"):
        assert rare in joined, f"Thiếu ký tự hiếm: {rare}"

    # Sạch lỗi trình bày và sạch chuỗi nội bộ
    assert "\ufffd" not in joined
    assert " -> " not in joined and " <-> " not in joined
    assert "`PUBLIC-DOMAIN`" not in joined
    assert "/Users/" not in joined
    assert "engine/" not in joined
    assert not re.search(r"iron\s*rule", joined, re.I)
    assert not re.search(r"\bparadigm\b", joined, re.I)
    assert not re.search(r"\bfounder\b", joined, re.I)
    assert "https://zh.wikisource.org/wiki/說文解字" in joined
    assert "https://zh.wikisource.org/wiki/經傳釋詞" in joined
    assert "https://zh.wikisource.org/wiki/康熙字典" in joined


def test_luc_thu_book_served_by_restored_books_api() -> None:
    from engine.yi_library.restored_books import (
        get_book_content,
        list_books,
        render_restored_book_pdf,
    )

    bid = "tu-dien-luc-thu-hu-tu-song-ngu-pd"
    assert any(b.get("book_id") == bid for b in list_books())
    content = get_book_content(bid)
    assert content["status"] == "ok" and len(content["content_md"]) >= 1000
    pdf_bytes, fname = render_restored_book_pdf(bid)
    assert fname.endswith(".pdf")
    assert pdf_bytes[:5] == b"%PDF-" and len(pdf_bytes) == PDF_PATH.stat().st_size
