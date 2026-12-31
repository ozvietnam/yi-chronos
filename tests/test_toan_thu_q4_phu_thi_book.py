"""Kiểm thử Đợt 20 Tử Vi: hợp tuyển PUBLIC-DOMAIN `toan-thu-q4-phu-thi`
(tr. 257–278 & 287–296, KHÔNG trùng tr. 279–286 hay Nhập Cốt Tiên Kinh tr. 297–299)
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
BOOK_ID = "toan-thu-q4-phu-thi"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID

_DEV_LEAK_RE = re.compile(
    r"(?:\b(?:ADR-\d+|PR\s*#|pytest|json|data/tu_vi|engine/|api/|Iron Rule|OZ Việt Nam|Anh Thắng|/goal|t_0|t_now|t_query|Campbell|1931|01a2[0-9a-f]{4}|p0\d{3}|r0\d{2}|star_null)\b"
    r"|<br\s*/?>|\$\$|\\bmod|A\s*∩\s*B)",
    re.I,
)


def test_toan_thu_q4_phu_thi_manifest_and_content_clean() -> None:
    manifest = json.loads((BOOK_DIR / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["book_id"] == BOOK_ID
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["school"] == "tu_vi"

    md = (BOOK_DIR / "content.md").read_text(encoding="utf-8")
    assert len(md.encode("utf-8")) >= 60_000
    assert not _DEV_LEAK_RE.search(md), f"Leak found: {_DEV_LEAK_RE.search(md)}"

    for marker in (
        "## Chương 1.",
        "## Chương 2.",
        "## Chương 3.",
        "## Chương 4.",
        "786",
        "216",
        "137",
        "67",
        "366",
        "100,0%",
        "Giới hạn phương pháp cần lưu ý:",
        "Lưu ý tư liệu lịch sử (phi định mệnh):",
        "bản quét gốc khuyết tr. 265",
        "Thất Sát triêu củng",
    ):
        assert marker in md, f"Missing marker: {marker}"

    # Kiểm chắc cả 2 dòng từ khóa có đủ nội dung thật và không có "tai" (NEG_KW gốc không có "tai")
    pos_line = next(ln for ln in md.splitlines() if "Tập từ khóa thuận đã đo:" in ln)
    neg_line = next(ln for ln in md.splitlines() if "Tập từ khóa cảnh báo đã đo:" in ln)
    pos_words = set(re.findall(r"\b\w+\b", pos_line))
    neg_words = set(re.findall(r"\b\w+\b", neg_line))
    assert {"cát", "quý", "phú"} <= pos_words, pos_line
    assert {"hung", "phá", "họa"} <= neg_words, neg_line
    assert "tai" not in neg_words, neg_line

    # Không có ký tự '*' đơn lẻ, '---', '}', '腔', '《', '》', 'Nhị lục nhất'
    cleaned = re.sub(r"\*\*[^*]+\*\*", "", md)
    assert "*" not in cleaned
    assert "\n---\n" not in md
    for bad in ("}", "腔", "《", "》", "Nhị lục nhất", "Tử Vi đẩu giáo", "Hoàng Vi Đẩu Số"):
        assert bad not in md, f"Found OCR artifact {bad!r}"

    # Tuyệt đối không trùng tr. 279–286 hoặc tr. 297–300 (thuộc sách Chiếu Đởm Kinh & Nhập Cốt)
    for dup_pg in list(range(279, 287)) + list(range(297, 301)):
        assert f"### Trang {dup_pg} " not in md

    from scripts.publish_toan_thu_q4_phu_thi_pdf import build_content

    assert build_content() == md


def test_toan_thu_q4_phu_thi_live_pdf_export() -> None:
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
    assert len(resp.content) >= 100_000

    import fitz

    doc = fitz.open(stream=resp.content, filetype="pdf")
    try:
        assert doc.page_count >= 21  # A4 xuất bản sẵn (#730) ít trang hơn A5 động
        full_text = re.sub(r"\s+", " ", "\n".join(page.get_text() for page in doc))
        assert "Hợp Tuyển Phú Thi Quyển 4" in full_text
        for bad in ("\ufffd", "*", "---", "|", "}", "腔", "《", "》"):
            assert bad not in full_text, f"Found {bad!r} in PDF"
    finally:
        doc.close()
