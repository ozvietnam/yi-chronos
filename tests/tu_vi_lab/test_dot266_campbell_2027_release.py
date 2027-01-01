"""Kiểm định gói mở khóa phạm vi công cộng Florence Campbell 1931 sau `2027-01-01T00:00:00Z` (Đợt 266)."""
from __future__ import annotations

import json
from pathlib import Path

import fitz

from engine.yi_library.restored_books import (
    get_book_content,
    list_books,
    render_restored_book_pdf,
)
from scripts.check_campbell_1931_gate import evaluate_campbell_gate

ROOT = Path(__file__).resolve().parents[2]
BOOK_ID = "campbell-your-days-are-numbered"
PDF_PATH = ROOT / "data/published/campbell-1931-inclusion-tham-chieu-viet-v1.0.pdf"


def test_campbell_2027_unlock_manifest_and_pdf() -> None:
    gate = evaluate_campbell_gate(ROOT)
    assert gate["status"] == "allowed"
    assert gate["unlocked"] is True
    assert gate["violations"] == []

    manifest = json.loads(
        (ROOT / "data/restored_books" / BOOK_ID / "manifest.json").read_text(encoding="utf-8")
    )
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["public_domain_unlocked_utc"] == "2027-01-01T00:00:00Z"
    assert manifest["published_pdf"] == "data/published/campbell-1931-inclusion-tham-chieu-viet-v1.0.pdf"

    assert PDF_PATH.is_file()
    size = PDF_PATH.stat().st_size
    assert size == manifest["pdf_bytes"]
    doc = fitz.open(str(PDF_PATH))
    try:
        assert len(doc) == manifest["pdf_pages"] == 5
        fonts = {f[3] for p in doc for f in p.get_fonts()}
        joined = "\n".join(p.get_text() for p in doc)
    finally:
        doc.close()

    font_blob = " ".join(fonts).lower()
    assert "be-vietnam-pro" in font_blob
    assert "courier" not in font_blob
    assert "times" not in font_blob
    assert "lastresort" not in font_blob
    assert "pingfang" not in font_blob
    assert "chưa chứa bản quét gốc năm 1931" in joined
    assert "99,42%" in joined and "97,49%" in joined and "66,50%" in joined
    assert "\ufffd" not in joined and " -> " not in joined and "engine/" not in joined
    for bad in (
        "check_campbell_1931_gate",
        "inclusion_table",
        "violations =",
        "Cổng UTC",
        "unlocked =",
        "allowed",
        "uniform_az_26",
        "scripts/",
        "WeasyPrint",
        "karmic_lessons",
        "hidden_passion",
        "subconscious_self",
        "data/published",
    ):
        assert bad not in joined, f"PDF rò chuỗi nội bộ: {bad}"

    # Xác minh API thư viện hiển thị & trả đúng từng byte PDF
    assert any(b.get("book_id") == BOOK_ID for b in list_books(public_only=True))
    content = get_book_content(BOOK_ID, public_only=True)
    assert content["status"] == "ok" and len(content["content_md"]) >= 1000
    for bad in (
        "check_campbell_1931_gate",
        "inclusion_table",
        "violations =",
        "Cổng UTC",
        "unlocked =",
        "allowed",
        "uniform_az_26",
        "scripts/",
        "Engine YI-Chronos",
        "karmic_lessons",
        "hidden_passion",
        "subconscious_self",
        "data/published",
        ".py",
    ):
        assert bad not in content["content_md"], f"content_md rò chuỗi nội bộ: {bad}"
    pdf_bytes, fname = render_restored_book_pdf(BOOK_ID)
    assert fname.endswith(".pdf")
    assert pdf_bytes[:5] == b"%PDF-" and len(pdf_bytes) == size
