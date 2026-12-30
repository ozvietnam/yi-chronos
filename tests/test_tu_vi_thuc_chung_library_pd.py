# -*- coding: utf-8 -*-
"""Kiểm thử ấn bản `tu-vi-thuc-chung-tong-hop` lên kệ web 6/6 + export-pdf WeasyPrint."""
from __future__ import annotations

import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books

_ROOT = Path(__file__).resolve().parents[1]
_DEV_LEAK_RE = re.compile(
    r"```|agy/|origin/main|PR\s*#?\d+|(?:engine|scripts|tests|docs|data|core|api|client)/"
    r"|ADR-\d+|Zero-PII|0-LLM|TIER_C|Iron Rule|EXIT=0|Kính gửi|Ý nghĩa cho CEO"
    r"|chủ dự án|\bpytest\b|\bworktree\b"
)


def test_tu_vi_thuc_chung_live_on_library_with_clean_pdf_export() -> None:
    books = {b["book_id"]: b for b in restored_books.list_books()}
    bid = "tu-vi-thuc-chung-tong-hop"
    assert bid in books
    meta = books[bid]
    assert meta["subject_id"] == "tu_vi"
    assert meta["public_domain"] is True
    assert meta["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert meta["maturity_rung"] == "NAC_4_XUAT_BAN"

    txt = (_ROOT / "data/restored_books" / bid / "content.md").read_text(encoding="utf-8")
    assert len(txt) > 50_000
    m = _DEV_LEAK_RE.search(txt)
    assert m is None, f"Rò chữ nội bộ: {m.group(0)} quanh {txt[max(0, m.start()-40):m.end()+40]!r}"
    for i, ln in enumerate(txt.splitlines(), 1):
        assert ln.count("`") % 2 == 0, f"Lệch backtick dòng {i}: {ln}"
        assert not ln.startswith("#### "), f"Heading #### dòng {i}: {ln}"

    client = TestClient(app)
    resp = client.get(f"/api/library/restored-books/{bid}/export-pdf")
    assert resp.status_code == 200, resp.text[:300]
    assert resp.headers.get("content-type", "").startswith("application/pdf")
    assert resp.content[:5] == b"%PDF-"
    assert len(resp.content) > 100_000
