# -*- coding: utf-8 -*-
"""Verify Balliett (1908/1917 PD) full edition + PDF v2.0 unlocks cleanly while Cheiro stays locked."""
from __future__ import annotations

from pathlib import Path

import pytest

from engine.yi_library.restored_books import render_restored_book_pdf

_ROOT = Path(__file__).resolve().parents[1]


def test_balliett_export_pdf_public_domain_and_cheiro_locked() -> None:
    md_path = _ROOT / "data/restored_books/balliett-philosophy-of-numbers/content.md"
    md_bytes = md_path.read_bytes()
    assert len(md_bytes) > 150_000, len(md_bytes)
    md_text = md_bytes.decode("utf-8")
    for line_no, line in enumerate(md_text.splitlines(), 1):
        assert line.count("`") % 2 == 0, (line_no, line[:80])
        assert not line.startswith("#### "), (line_no, line[:80])
    assert "user output" not in md_text.lower()
    assert "forbid clinical" not in md_text.lower()

    rendered = render_restored_book_pdf("balliett-philosophy-of-numbers")
    assert rendered is not None
    pdf_bytes, filename = rendered
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 100_000, len(pdf_bytes)
    assert filename == "yi-chronos-balliett-philosophy-of-numbers.pdf"

    with pytest.raises(PermissionError):
        render_restored_book_pdf("cheiro-book-of-numbers")

    pub_pdf = _ROOT / "data/published/balliett-philosophy-of-numbers-v2.0.pdf"
    assert pub_pdf.is_file(), pub_pdf
    raw = pub_pdf.read_bytes()
    assert raw.startswith(b"%PDF-")
    assert len(raw) > 150_000, len(raw)
