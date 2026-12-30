# -*- coding: utf-8 -*-
"""Verify Balliett (1908/1917 PD) unlocks PDF export while Cheiro (1959 reprint OCR) stays locked."""
from __future__ import annotations

from pathlib import Path

import pytest

from engine.yi_library.restored_books import render_restored_book_pdf

_ROOT = Path(__file__).resolve().parents[1]


def test_balliett_export_pdf_public_domain_and_cheiro_locked() -> None:
    rendered = render_restored_book_pdf("balliett-philosophy-of-numbers")
    assert rendered is not None
    pdf_bytes, filename = rendered
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 5_000
    assert filename == "yi-chronos-balliett-philosophy-of-numbers.pdf"

    with pytest.raises(PermissionError):
        render_restored_book_pdf("cheiro-book-of-numbers")

    pub_pdf = _ROOT / "data/published/balliett-philosophy-of-numbers-v1.0.pdf"
    assert pub_pdf.is_file(), pub_pdf
    raw = pub_pdf.read_bytes()
    assert raw.startswith(b"%PDF-")
    assert len(raw) > 20_000
