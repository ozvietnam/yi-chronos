# -*- coding: utf-8 -*-
"""Kiểm thử nghiêm ngặt ấn bản `tu-vi-thuc-chung-tong-hop` (6/6 web + export-pdf WeasyPrint)."""
from __future__ import annotations

import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books

_ROOT = Path(__file__).resolve().parents[1]
_DEV_LEAK_RE = re.compile(
    r"```|agy/|origin/main|PR\s*#?\d+|(?:engine|scripts|tests|docs|data|core|api|client)/"
    r"|ADR-\d+|Zero-PII|0-LLM|TIER_C|Iron Rule|EXIT=0|Kính gửi|Ý nghĩa cho CEO|CEO"
    r"|Anh Thắng|chủ dự án|ban biên tập|/goal|A ∩ B|01a2bd5b|\bOZ\b"
    r"|campbell|Campbell\s+1931|check_campbell|\.py\b|\.md\b|\.json\b|\.jsonl\b|\.sqlite|\.dữ liệu"
    r"|bài kiểm định lịch sử|hệ thống đối soát|<br\s*/?>|\$\$|\\bmod|\\frac|\\binom"
    r"|\bpytest\b|\bworktree\b|\bcommit\b|\brebase\b|\bmerge\b|\bbranch\b|\bM-\d+\b",
    re.I,
)


def _check_markdown_tables(text: str) -> None:
    lines = text.splitlines()
    i = 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            expected_cols = lines[i].strip().strip("|").count("|") + 1
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                cols = lines[j].strip().strip("|").count("|") + 1
                assert cols == expected_cols, f"Lệch cột bảng dòng {j+1}: {expected_cols} vs {cols}"
                j += 1
            i = j
        else:
            i += 1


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
    assert len(txt) > 100_000
    assert txt.count("# Chương ") == 19
    m = _DEV_LEAK_RE.search(txt)
    assert m is None, f"Rò chữ nội bộ: {m.group(0)!r} quanh {txt[max(0, m.start()-40):m.end()+40]!r}"
    for i, ln in enumerate(txt.splitlines(), 1):
        assert ln.count("`") % 2 == 0, f"Lệch backtick dòng {i}: {ln}"
        assert not ln.startswith("#### "), f"Heading #### dòng {i}: {ln}"
        assert not ln.startswith(" - "), f"Lệch thụt lề danh sách dòng {i}: {ln}"
    _check_markdown_tables(txt)

    client = TestClient(app)
    resp = client.get(f"/api/library/restored-books/{bid}/export-pdf")
    assert meta["title"] == "Tử Vi Thực Chứng — Tổng Tập 79 Chuyên Khảo (v2.0)"
    assert resp.status_code == 200, resp.text[:300]
    assert resp.headers.get("content-type", "").startswith("application/pdf")
    assert resp.content[:5] == b"%PDF-"
    assert resp.content == (_ROOT / "data/published/tu-vi-thuc-chung-tong-hop-v2.0.pdf").read_bytes()
