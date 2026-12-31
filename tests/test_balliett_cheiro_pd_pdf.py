# -*- coding: utf-8 -*-
"""Verify Balliett (1908/1917 PD) full edition + PDF v2.0 unlocks cleanly while Cheiro stays locked."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from engine.yi_library.restored_books import render_restored_book_pdf

_ROOT = Path(__file__).resolve().parents[1]


def test_balliett_export_pdf_public_domain_and_cheiro_locked() -> None:
    book_dir = _ROOT / "data/restored_books/balliett-philosophy-of-numbers"
    md_path = book_dir / "content.md"
    manifest_path = book_dir / "manifest.json"
    md_bytes = md_path.read_bytes()
    assert len(md_bytes) > 150_000, len(md_bytes)
    md_text = md_bytes.decode("utf-8")

    # manifest phải khớp tuyệt đối bytes_utf8
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["bytes_utf8"] == len(md_bytes)

    for line_no, line in enumerate(md_text.splitlines(), 1):
        assert line.count("`") % 2 == 0, (line_no, line[:80])
        assert not line.startswith("#### "), (line_no, line[:80])
    assert "user output" not in md_text.lower()
    assert "forbid clinical" not in md_text.lower()

    # Preface phải còn trọn đoạn mở đầu (> 300 ký tự trước "With greetings")
    pref_start = md_text.index("### Preface (Lời Tựa Nguyên Bản)")
    pref_end = md_text.index("With greetings,", pref_start)
    preface_body = md_text[pref_start:pref_end].split("\n\n", 1)[1].strip()
    assert len(preface_body) > 300, len(preface_body)
    assert "through the philosophy of numbers" in preface_body

    # CHAPTER XXVIII phải giữ đủ các đoạn mở đầu bắt đầu bằng "THESE states" trước "ALABAMA"
    ch28_start = md_text.index("### CHAPTER XXVIII —")
    ch28_alabama = md_text.index("ALABAMA", ch28_start)
    ch28_intro = md_text[ch28_start:ch28_alabama]
    assert "THESE states vibrate to the turbulent number 4." in ch28_intro
    assert "strong physical vibrations" in ch28_intro

    # Không còn rác OCR lẻ `113)`, `qd II` hay `SO` trước `P vibrates`
    assert "\n113)\n" not in md_text
    assert "113)" not in md_text
    assert "128)" not in md_text
    assert "qd II" not in md_text
    assert "SO\n\nP vibrates" not in md_text

    # Phần I sạch khóa snake_case và nhãn tiếng Anh thô
    part1 = md_text.split("## Phần II —", 1)[0]
    for leaked in (
        "unity_source",
        "name_past_birth_present",
        "letter_map_pythagorean",
        "full_octave_C",
        "full_octave_D",
        "CONFLICT:",
        "Partial:",
    ):
        assert leaked not in part1, leaked
    assert not re.search(r"\b[a-z]+_[a-z_]+\b", part1), "Còn khóa snake_case ở Phần I"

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

    try:
        import fitz  # type: ignore[import-not-found]
    except ImportError:
        fitz = None

    if fitz is not None:
        doc = fitz.open(pub_pdf)
        try:
            assert len(doc) == 46, len(doc)
            rect = doc[0].rect
            assert 590 <= rect.width <= 600 and 838 <= rect.height <= 846, rect
            forbidden_fonts: list[str] = []
            for pno, page in enumerate(doc):
                for f in page.get_fonts():
                    fname = str(f[3])
                    if any(bad in fname for bad in ("Times-New-Roman", "Menlo", "Courier", "Georgia", "LastResort")):
                        forbidden_fonts.append(f"p{pno + 1}:{fname}")
            assert forbidden_fonts == [], forbidden_fonts[:10]
            pdf_text = "\n".join(page.get_text() for page in doc)
        finally:
            doc.close()
        assert "&amp;" not in pdf_text
        assert "through the philosophy of numbers" in pdf_text
        assert "THESE states" in pdf_text
        for leaked in (
            "unity_source",
            "full_octave_C",
            "full_octave_D",
            "CONFLICT:",
            "Partial:",
            "113)",
            "128)",
            "qd II",
        ):
            assert leaked not in pdf_text, leaked
