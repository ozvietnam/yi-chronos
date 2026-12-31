# -*- coding: utf-8 -*-
"""Verify Bat Tu & Trach Nhat Tet 2027 PD editions are live on web Library with clean content & PDF export."""
from __future__ import annotations

import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books

_ROOT = Path(__file__).resolve().parents[1]
_DEV_LEAK_RE = re.compile(
    r"```|agy/|origin/main|PR\s*#?\d+|(?:engine|scripts|tests|docs|data|core|api|client)/"
    r"|ADR-\d+|Zero-PII|0-LLM|TIER_C|Iron Rule|EXIT=0|Kính gửi|Ý nghĩa cho CEO|Đợt 11 — Hạng Mục"
    r"|hệ thống đối soát,\s*hệ thống đối soát|\(nhánh\s*\)|[a-z][a-z0-9-]*0\s*→|hệ hệ thống|chủ dự án|\bpytest\b"
)


def _check_markdown_tables(text: str, bid: str) -> None:
    lines = text.splitlines()
    i = 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            header_clean = re.sub(r"`[^`]*`", "", lines[i])
            expected_cols = header_clean.strip().strip("|").count("|") + 1
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                cleaned = re.sub(r"`[^`]*`", "", lines[j])
                cols = cleaned.strip().strip("|").count("|") + 1
                assert cols == expected_cols, (bid, j + 1, expected_cols, cols, lines[j])
                j += 1
            i = j
        else:
            i += 1


def test_bat_tu_and_trach_nhat_live_on_library_with_clean_pdf_export() -> None:
    client = TestClient(app)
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

        md_text = (_ROOT / "data/restored_books" / bid / "content.md").read_text(encoding="utf-8")
        leak = _DEV_LEAK_RE.search(md_text)
        assert leak is None, (bid, leak.group(0))
        for lno, line in enumerate(md_text.splitlines(), 1):
            assert line.count("`") % 2 == 0, (bid, lno, line)
            assert not line.startswith("#### "), (bid, lno, line)
        _check_markdown_tables(md_text, bid)

        r_content = client.get(f"/api/library/restored-books/{bid}/content")
        assert r_content.status_code == 200, bid
        r_pdf = client.get(f"/api/library/restored-books/{bid}/export-pdf")
        assert r_pdf.status_code == 200, bid
        assert r_pdf.content.startswith(b"%PDF-"), bid
        assert len(r_pdf.content) > 20_000, (bid, len(r_pdf.content))

        fitz = pytest.importorskip("fitz")
        doc = fitz.open(stream=r_pdf.content, filetype="pdf")
        file_uris: list[str] = []
        last_resort: list[str] = []
        forbidden_fonts: list[str] = []
        raw_h4: list[int] = []
        for pno, p in enumerate(doc):
            if "#### " in p.get_text():
                raw_h4.append(pno + 1)
            for l in p.get_links():
                if str(l.get("uri") or "").startswith("file://"):
                    file_uris.append(f"p{pno + 1}:{l.get('uri')}")
            for f in p.get_fonts():
                fname = str(f[3])
                if "LastResort" in fname:
                    last_resort.append(f"p{pno + 1}:{fname}")
                if bid == "trach-nhat-xong-dat-tet-2027" and any(
                    bad in fname for bad in ("Times-New-Roman", "Courier", "Menlo")
                ):
                    forbidden_fonts.append(f"p{pno + 1}:{fname}")
        assert file_uris == [], (bid, file_uris[:5])
        assert last_resort == [], (bid, last_resort[:5])
        assert forbidden_fonts == [], (bid, forbidden_fonts[:5])
        assert raw_h4 == [], (bid, raw_h4[:5])

    # Đợt 78 & Đợt 90: Cẩm nang Tết 2027 phải có Phần 6 (Kỳ Môn + Dạ Tý) và Phần 7 (Lập Xuân + Phi Tinh 36 năm + Thần Số 11/2)
    tet_md = (_ROOT / "data/restored_books/trach-nhat-xong-dat-tet-2027/content.md").read_text(encoding="utf-8")
    for token in (
        "## Phần 6", "32/120", "28/120", "Mùng 1–7 đồng thuận 100%", "Dạ Tý",
        "## Phần 7", "04/02/2027", "08:45:59", "29 Chạp", "55,56%", "47,22%", "10,38%", "0/55.152", "25,20%",
        "## Phần 8", "354 ngày", "2028-01-26", "107/354", "30,23%", "0,967", "91,67%",
        "## Phần 9", "525.600 phút", "19,61%", "94,0025", "79,90%", "55.152 ngày", "50,01%", "0,004",
        "## Phần 10", "3.653 ngày", "82,20%", "81,25%", "5/8 hướng", "7/8 hướng", "27,12%", "23,45%",
        "83/83 ngày = **100,00%**", "Đông Bắc",
    ):
        assert token in tet_md, f"Thiếu nội dung Phần 6/7 trong cẩm nang Tết 2027: {token!r}"
    assert "giờ Tý đêm 30" not in tet_md, "Năm 2027 tháng Chạp thiếu (29 ngày), không có đêm 30!"
    assert re.findall(r"[A-Za-z0-9_./-]+\.py\b", tet_md) == [], "Còn tên tệp .py trong cẩm nang Tết 2027"
