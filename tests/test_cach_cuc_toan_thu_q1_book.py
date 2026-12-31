"""Kiểm thử Đợt 27 Tử Vi: sách PUBLIC-DOMAIN `cach-cuc-toan-thu-q1`
(134 cách cục Toàn Thư quyển 1 kèm tần suất trên 518.400 lá số,
6 phép chứng minh bất khả thi và 10 mục chưa lượng hóa) — 6/6 PDF sống.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books

ROOT = Path(__file__).resolve().parents[1]
BOOK_ID = "cach-cuc-toan-thu-q1"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID

_DEV_LEAK_RE = re.compile(
    r"(?:\b(?:ADR-\d+|PR\s*#|pytest|json|data/tu_vi|scripts/|engine/|api/|Iron Rule|OZ Việt Nam|Anh Thắng|/goal|t_0|t_now|t_query|Campbell|1931|em ngờ)\b"
    r"|máy ghi là|để máy kiểm|trang tệp|chính sách này|xem cách kế"
    r"|<br\s*/?>|\$\$|\\bmod)",
    re.I,
)


def test_cach_cuc_toan_thu_q1_manifest_and_content() -> None:
    manifest = json.loads((BOOK_DIR / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["book_id"] == BOOK_ID
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["school"] == "tu_vi"

    md = (BOOK_DIR / "content.md").read_text(encoding="utf-8")
    assert len(md.encode("utf-8")) >= 30_000
    assert manifest["bytes_utf8"] == len(md.encode("utf-8"))
    assert "PUBLIC-DOMAIN" not in md
    assert not _DEV_LEAK_RE.search(md), f"Leak found: {_DEV_LEAK_RE.search(md)}"

    for marker in (
        "## Chương 1.",
        "## Chương 2.",
        "## Chương 3.",
        "## Chương 4.",
        "134 cách cục",
        "89 cách cát",
        "36 cách trung tính",
        "9 cách hung/cảnh báo",
        "6 phép chứng minh bất khả thi",
        "10 mục chưa lượng hóa",
        "Hình tù giáp ấn",
        "Tài Ấm giáp ấn",
        "Tài Ấn giáp Lộc",
        "Kim dư phù giá",
        "Thiên Mã gặp Kình Dương",
        "Ấm Ấn củng Thân",
        "Số lá / 518.400",
        "86.400",
        "126 / 518.400",
        "13.032 lá đủ hình nhưng bị phá",
        "mục 3 (Cự Môn Thìn, Tuất, người năm Tân)",
        "#### 134. ",
    ):
        assert marker in md, f"Missing marker: {marker}"
    assert "~" not in md, "Unexpected ~ approximation remaining in exact-count edition"

    cleaned = re.sub(r"\*\*[^*]+\*\*", "", md)
    assert "*" not in cleaned
    assert "\n---\n" not in md
    assert "«" not in md and "»" not in md

    from scripts.publish_cach_cuc_toan_thu_q1_pdf import build_content

    assert build_content() == md


def test_cach_cuc_toan_thu_q1_live_pdf_export() -> None:
    assert restored_books.resolve_category(BOOK_ID) == "Tử Vi Đẩu Số"
    books = {b["book_id"]: b for b in restored_books.list_books()}
    assert BOOK_ID in books
    meta = books[BOOK_ID]
    assert meta["subject_id"] == "tu_vi"
    assert meta["public_domain"] is True
    assert meta["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert meta["maturity_rung"] == "NAC_4_XUAT_BAN"

    resp = TestClient(app).get(f"/api/library/restored-books/{BOOK_ID}/export-pdf")
    assert resp.status_code == 200, resp.text[:300]
    assert resp.headers.get("content-type", "").startswith("application/pdf")
    assert resp.content.startswith(b"%PDF")
    assert len(resp.content) >= 80_000

    try:
        import fitz
    except ImportError:
        fitz = None

    if fitz is not None:
        doc = fitz.open(stream=resp.content, filetype="pdf")
        try:
            assert doc.page_count >= 22  # A4 xuất bản sẵn (#730) ít trang hơn A5 động
            full_text = re.sub(r"\s+", " ", "\n".join(page.get_text() for page in doc))
            assert "134 Cách Cục Quyển 1" in full_text
            for bad in ("\ufffd", "*", "---", "|"):
                assert bad not in full_text, f"Found {bad!r} in PDF"
        finally:
            doc.close()
