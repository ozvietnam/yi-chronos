"""Kiểm thử Đợt 18 Tử Vi: sách PUBLIC-DOMAIN `chieu-dom-nhap-cot-q4`
(Chiếu Đởm Kinh 18 Phi Tinh + Nhập Cốt Tiên Kinh — Khảo Lục Quyển 4 Toàn Thư)
đạt chuẩn 6/6 trên Thư viện web + export-pdf WeasyPrint.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books

ROOT = Path(__file__).resolve().parents[1]
BOOK_ID = "chieu-dom-nhap-cot-q4"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID

_DEV_LEAK_RE = re.compile(
    r"(?:\b(?:ADR-\d+|PR\s*#|pytest|json|data/tu_vi|engine/|api/|Iron Rule|OZ Việt Nam|Anh Thắng|/goal|t_0|t_now|t_query|Campbell|1931|01a2[0-9a-f]{4}|p0\d{3}|r0\d{2})\b"
    r"|<br\s*/?>|\$\$|\\bmod|A\s*∩\s*B|\(default\)|Số thứ tự trang)",
    re.I,
)


def test_chieu_dom_nhap_cot_q4_manifest_and_content_clean():
    manifest = json.loads((BOOK_DIR / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["book_id"] == BOOK_ID
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["school"] == "tu_vi"

    md = (BOOK_DIR / "content.md").read_text(encoding="utf-8")
    assert len(md.encode("utf-8")) >= 20_000
    assert not _DEV_LEAK_RE.search(md), f"Leak found: {_DEV_LEAK_RE.search(md)}"

    # Confirm all 6 chapters, key classical texts, and exact TN17 orthogonality figures.
    for marker in (
        "## Chương 1.",
        "## Chương 2.",
        "## Chương 3.",
        "## Chương 4.",
        "## Chương 5.",
        "## Chương 6.",
        "0,0067",
        "0,9631",
        "十八星转，在人变通",
        "Thân nịch giang hồ cách",
        "Xà nhập long cung cách",
        "Cung Huynh Đệ (33 dòng trích)",
        "Cung Tướng Mạo (34 dòng trích)",
        "tạm cắt ở mốc 400 ký tự",
        "Lưu ý văn bản học:",
        "Phân loại gốc",
    ):
        assert marker in md, f"Missing expected marker: {marker}"

    # Verify zero literal '*' outside **bold**, zero '---' HR lines, zero blind arrow wording, and reproducible build.
    cleaned = re.sub(r"\*\*[^*]+\*\*", "", md)
    assert "*" not in cleaned, "Stray literal '*' found in content.md"
    assert "\n---\n" not in md, "Literal '---' rule leaks into WeasyPrint PDF"
    assert "sang vinh" not in md and "sang cát" not in md and "sang bác học" not in md
    assert "Tử Vi Đẩu Số. hay" not in md

    from scripts.publish_chieu_dom_nhap_cot_pdf import build_content

    assert build_content() == md, "content.md drifted from publish_chieu_dom_nhap_cot_pdf.build_content()"


def test_chieu_dom_nhap_cot_q4_catalog_and_live_pdf_export():
    assert restored_books.resolve_category(BOOK_ID) == "Tử Vi Đẩu Số"
    books = {b["book_id"]: b for b in restored_books.list_books()}
    assert BOOK_ID in books, f"{BOOK_ID} missing from restored_books.list_books()"
    meta = books[BOOK_ID]
    assert meta["subject_id"] == "tu_vi"
    assert meta["public_domain"] is True
    assert meta["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert meta["maturity_rung"] == "NAC_4_XUAT_BAN"

    client = TestClient(app)
    resp = client.get(f"/api/library/restored-books/{BOOK_ID}/export-pdf")
    assert resp.status_code == 200, resp.text[:300]
    assert resp.headers.get("content-type", "").startswith("application/pdf")
    pdf_bytes = resp.content
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) >= 40_000

    import fitz

    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    try:
        assert doc.page_count >= 12
        full_text = "\n".join(page.get_text() for page in doc)
        assert "Chiếu Đởm Kinh" in full_text
        assert "Nhập Cốt Tiên Kinh" in full_text
        assert "\ufffd" not in full_text
        assert "*" not in full_text, "Literal '*' leaked into rendered PDF"
        assert "---" not in full_text, "Literal '---' leaked into rendered PDF"
        assert "sang cát" not in full_text and "sang vinh" not in full_text
        assert "Tử Vi Đẩu Số." not in full_text
        assert "Tử Vi Đẩu Số. hay" not in full_text
    finally:
        doc.close()
