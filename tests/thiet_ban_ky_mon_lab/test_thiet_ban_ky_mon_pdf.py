"""Kiểm thử khóa hồi quy Đợt 169: ấn bản PDF `thiet-ban-ky-mon-thuc-chung-tong-hop-v1.0.pdf`."""
from __future__ import annotations

import json
import re
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]
PDF = ROOT / "data/published/thiet-ban-ky-mon-thuc-chung-tong-hop-v1.0.pdf"
BOOK_DIR = ROOT / "data/restored_books/thiet-ban-ky-mon-thuc-chung-tong-hop"


def test_thiet_ban_ky_mon_pdf_and_manifest_clean():
    assert PDF.is_file()
    raw = PDF.read_bytes()
    assert raw[:5] == b"%PDF-"
    assert len(raw) > 400_000

    doc = fitz.open(str(PDF))
    assert len(doc) >= 10
    toc = doc.get_toc()
    assert len(toc) >= 30

    full = "\n".join(p.get_text() for p in doc)
    assert len(re.findall(r"\*[^*\s]", full)) == 0
    leaks = re.findall(
        r"\.py\b|\.json\b|ADR-\d+|Iron Rule|sqlite3|Anh Thắng|LỖI P0|pytest|EXIT=|1988|founder|engine/|data/|core/|api/|client/|scripts/|tests/",
        full,
        re.I,
    )
    assert leaks == [], leaks
    bad_chars = [
        ch for ch in full if ord(ch) in (0xFFFD, 0x25CC) or 0x0B00 <= ord(ch) <= 0x0B7F
    ]
    assert bad_chars == []

    # Khớp đủ 4 chương chính
    for marker in (
        "Chương 1 — Giải Phẫu Thiết Bản Thần Số",
        "Chương 2 — Giải Phẫu Kỳ Môn Độn Giáp",
        "Chương 3 — Kiểm Toán Bảng Khởi Số Đối Xứng 749 Cặp",
        "Chương 4 — Kiểm Toán Toàn Phần 60 Hoa Giáp Phép Khảo Khắc",
        "749/749",
        "36,40",
        "18,72",
    ):
        assert marker in full, marker

    manifest = json.loads((BOOK_DIR / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["published_pdf"] == "data/published/thiet-ban-ky-mon-thuc-chung-tong-hop-v1.0.pdf"
    content_bytes = (BOOK_DIR / "content.md").read_bytes()
    assert manifest["bytes_utf8"] == len(content_bytes)
    content_txt = content_bytes.decode("utf-8")
    assert "$" not in content_txt
    assert "***" not in content_txt
    assert content_txt.endswith("\n") and not content_txt.endswith("\n\n")
    assert "log₂ 518.400 = 18,9837" in content_txt
    for stale in (
        "age_marks_raw",
        "NGU_AM_MAP",
        "lap_thiet_ban_so",
        "detect_cach_cuc",
        "cross_ref_tu_vi",
        "composite_score",
        "death_year",
        "hex_simple",
        "roadmap.md",
        "_flu",
        "_tien_thien_menh_so",
        "if thien_can",
        "Bảng bảng Ngũ Âm",
        "bộ tính tiết khí bộ tính tiết khí",
        "tiết khí bộ tính tiết khí",
        "Trùng hàng bảng Ngũ Âm trùng hàng",
        "bảng dự phòng bảng đơn giản dự phòng",
        "năm đỉnh cao (năm đỉnh cao)",
        "điểm tổng hợp (điểm tổng hợp",
        "uncertain-qwen",
        "mineru-only",
        "Đợt 163",
        "hậu bản vá #940",
        "Bản vá #940",
        "#940",
    ):
        assert stale not in full, stale
        assert stale not in content_txt, stale
