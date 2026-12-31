"""Kiểm thử Đợt 22 Tử Vi: sổ tay đối chiếu công thức an sao PUBLIC-DOMAIN
`so-tay-phep-an-tu-vi` (86 quy tắc kèm bảng tra công thức, 14 khẩu quyết
riêng biệt / 28 lượt dẫn chiếu, 23 điểm khác biệt, 8 nguồn thư mục)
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
BOOK_ID = "so-tay-phep-an-tu-vi"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID

_DEV_LEAK_RE = re.compile(
    r"(?:\b(?:ADR-\d+|PR\s*#|pytest|json|data/tu_vi|engine/|api/|Iron Rule|OZ Việt Nam|Anh Thắng|/goal|t_0|t_now|t_query|Campbell|1931|em ngờ)\b"
    r"|mười sách khác trong thư viện|máy lấy|chọn được phái|xem bảng đối chiếu|đều từ Toàn Thư|Xương/Khúc\.\.\."
    r"|<br\s*/?>|\$\$|\\bmod)",
    re.I,
)


def test_so_tay_phep_an_tu_vi_manifest_and_content_clean() -> None:
    manifest = json.loads((BOOK_DIR / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["book_id"] == BOOK_ID
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["school"] == "tu_vi"

    md = (BOOK_DIR / "content.md").read_text(encoding="utf-8")
    assert len(md.encode("utf-8")) >= 25_000
    assert not _DEV_LEAK_RE.search(md), f"Leak found: {_DEV_LEAK_RE.search(md)}"

    for marker in (
        "## Chương 1.",
        "## Chương 2.",
        "## Chương 3.",
        "## Chương 4.",
        "86 quy tắc an sao",
        "14 khẩu quyết Hán văn cổ ngắn (28 lượt dẫn chiếu)",
        "23 điểm khác biệt",
        "### 1. Mệnh",
        "### 86. ",
        "Lưu ý văn bản:",
        "Theo can năm: Giáp→Dần",
        "Theo can năm: Giáp→Sửu",
        "Theo chi Mệnh: Tý→Tham Lang",
        "Thứ tự 12 sao: Thái Tuế → Thiếu Dương",
        "Đối xứng qua trục Dần–Thân so với Tử Vi",
        "một tuần gồm 10 cặp can–chi trong 60 Hoa Giáp",
        "để định Đẩu Quân (tháng Giêng của năm hạn)",
        "Lập 5 sao lưu theo can năm hạn",
        "mục #6, #31, #32, #45, #55",
        "Thấu Thiên",
        "Hỏa Tinh",
        "Linh Tinh",
        "Nguyệt Đức",
    ):
        assert marker in md, f"Missing marker: {marker}"

    cleaned = re.sub(r"\*\*[^*]+\*\*", "", md)
    assert "*" not in cleaned
    assert "\n---\n" not in md
    assert "«" not in md and "»" not in md

    from scripts.publish_so_tay_phep_an_tu_vi_pdf import build_content

    assert build_content() == md


def test_so_tay_phep_an_tu_vi_live_pdf_export() -> None:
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
    assert len(resp.content) >= 60_000

    import fitz

    doc = fitz.open(stream=resp.content, filetype="pdf")
    try:
        assert doc.page_count >= 14  # A4 xuất bản sẵn (#730) ít trang hơn A5 động
        full_text = re.sub(r"\s+", " ", "\n".join(page.get_text() for page in doc))
        assert "Sổ Tay Đối Chiếu Phép An Sao Tử Vi" in full_text
        for bad in ("\ufffd", "*", "---", "|"):
            assert bad not in full_text, f"Found {bad!r} in PDF"
    finally:
        doc.close()