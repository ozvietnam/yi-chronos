# -*- coding: utf-8 -*-
"""Verify Balliett (1908/1917 PD) and Cheiro (1926 PD) unlock PDF export safely."""
from __future__ import annotations

from pathlib import Path

from engine.yi_library.restored_books import render_restored_book_pdf

_ROOT = Path(__file__).resolve().parents[1]


def test_balliett_and_cheiro_export_pdf_public_domain() -> None:
    for book_id in ("balliett-philosophy-of-numbers", "cheiro-book-of-numbers"):
        rendered = render_restored_book_pdf(book_id)
        assert rendered is not None, book_id
        pdf_bytes, filename = rendered
        assert pdf_bytes.startswith(b"%PDF-"), book_id
        assert len(pdf_bytes) > 5_000, (book_id, len(pdf_bytes))
        assert filename == f"yi-chronos-{book_id}.pdf"

    pub_pdf = _ROOT / "data/published/balliett-philosophy-of-numbers-v1.0.pdf"
    assert pub_pdf.is_file(), pub_pdf
    raw = pub_pdf.read_bytes()
    assert raw.startswith(b"%PDF-")
    assert len(raw) > 20_000
