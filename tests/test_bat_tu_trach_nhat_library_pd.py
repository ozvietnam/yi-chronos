# -*- coding: utf-8 -*-
"""Verify Bat Tu & Trach Nhat Tet 2027 PD editions are live on web Library with export-pdf."""
from __future__ import annotations

import pytest

from engine.yi_library import restored_books


def test_bat_tu_and_trach_nhat_live_on_library_with_pdf_export() -> None:
    books = {b["book_id"]: b for b in restored_books.list_books()}
    expected = {
        "bat-tu-thuc-chung-tong-hop": "bat_tu",
        "trach-nhat-xong-dat-tet-2027": "lich_phong_thuy",
    }
    for bid, subj in expected.items():
        assert bid in books, bid
        b = books[bid]
        assert b["subject_id"] == subj
        assert b["public_domain"] is True
        assert b["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert b["maturity_rung"] == "NAC_4_XUAT_BAN"

        rendered = restored_books.render_restored_book_pdf(bid)
        assert rendered is not None, bid
        pdf_bytes, filename = rendered
        assert pdf_bytes.startswith(b"%PDF-"), bid
        assert len(pdf_bytes) > 20_000, (bid, len(pdf_bytes))
        assert filename == f"yi-chronos-{bid}.pdf"

        fitz = pytest.importorskip("fitz")
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        file_uris = [
            l.get("uri")
            for p in doc
            for l in p.get_links()
            if str(l.get("uri") or "").startswith("file://")
        ]
        assert file_uris == [], (bid, file_uris[:5])
