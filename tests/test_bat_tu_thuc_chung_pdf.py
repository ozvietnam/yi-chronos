# -*- coding: utf-8 -*-
"""Verify compiled Bát Tự Thực Chứng compendium PDF v1.0 layout, fonts, links & hygiene."""
from __future__ import annotations

from pathlib import Path

import fitz

_ROOT = Path(__file__).resolve().parents[1]


def test_bat_tu_thuc_chung_pdf_v1_quality_and_hygiene() -> None:
    pdf_path = _ROOT / "data/published/bat-tu-thuc-chung-tong-hop-v1.0.pdf"
    assert pdf_path.is_file(), pdf_path
    raw = pdf_path.read_bytes()
    assert raw.startswith(b"%PDF-")
    assert len(raw) > 50_000

    doc = fitz.open(str(pdf_path))
    assert len(doc) >= 40, len(doc)

    file_uris: list[str] = []
    last_resort_fonts: list[str] = []
    for pno, page in enumerate(doc):
        for link in page.get_links():
            uri = str(link.get("uri") or "")
            if uri.startswith("file://"):
                file_uris.append(f"p{pno + 1}:{uri}")
        for font in page.get_fonts():
            if "LastResort" in str(font[3]):
                last_resort_fonts.append(f"p{pno + 1}:{font[3]}")

    assert file_uris == [], file_uris[:5]
    assert last_resort_fonts == [], last_resort_fonts[:5]

    toc = doc.get_toc()
    assert len(toc) >= 35, len(toc)
    # Last page must not be a lonely 1-line colophon orphan
    assert len(doc[-1].get_text().strip()) > 120
    # Verify at least one wide table got rendered in A4 landscape (width > height)
    assert any(p.rect.width > p.rect.height for p in doc)
