"""Kiểm thử khóa hồi quy Đợt 175: ấn bản PDF `than-so-thuc-chung-tong-hop-v1.0.pdf`."""
from __future__ import annotations

import json
import re
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "data/published/than-so-thuc-chung-tong-hop-v1.0.pdf"
BOOK_DIR = ROOT / "data/restored_books/than-so-thuc-chung-tong-hop"


def test_than_so_pdf_and_manifest_clean():
    assert PDF.is_file()
    raw = PDF.read_bytes()
    assert raw[:5] == b"%PDF-"
    # Bỏ mũi tên nghiêng → ở dòng 0,5934 giúp WeasyPrint khỏi nhúng PingFang-SC-Oblique (~60 KB), còn ~212 KB / 7 trang.
    assert len(raw) > 200_000

    doc = fitz.open(str(PDF))
    assert 6 <= len(doc) <= 9
    toc = doc.get_toc()
    assert len(toc) >= 18

    full = "\n".join(p.get_text() for p in doc)
    assert len(re.findall(r"\*[^*\s]", full)) == 0
    leaks = re.findall(
        r"\.py\b|\.json\b|ADR-\d+|Iron Rule|sqlite3|Anh Thắng|LỖI P0|pytest|EXIT=|engine/|data/|core/|api/|client/|scripts/|tests/|agy/|dân số",
        full,
        re.I,
    )
    assert leaks == [], leaks
    bad_chars = [
        ch for ch in full if ord(ch) in (0xFFFD, 0x25CC) or 0x0B00 <= ord(ch) <= 0x0B7F
    ]
    assert bad_chars == []

    for marker in (
        "Chương 1 — Đối Chiếu Pytago / Chaldean & Kiểm Chứng Chống Barnum",
        "Chương 2 — Giải Phẫu 200 Năm Ngày Sinh, Số Chủ 33 & Ma Trận Tương Hợp 81⁴",
        "Chương 3 — Bốn Đỉnh Vận, Bốn Thử Thách & Định Lý Bất Khả Thi P3 ≠ 33",
        "73.049",
        "10,02%",
        "11,30%",
        "71,20",
        "62,96%",
        "40,37",
        "1.320",
        "0,2762",
        "0,1275",
        "0,8522",
        "0,6638",
    ):
        assert marker in full, marker

    for stale in (
        "0,2768", "0,1280", "0,8525", "0,6630",
        "0,9574", "0,9538", "0,7955", "0,5934", "Sau Đợt 7", "Đợt 7 chuyển sang",
        "Zero-PII", "role_matched", "system_label_vi", "karmic_lessons", "hidden_passion",
    ):
        assert stale not in full, stale

    manifest = json.loads((BOOK_DIR / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["published_pdf"] == "data/published/than-so-thuc-chung-tong-hop-v1.0.pdf"
    content_bytes = (BOOK_DIR / "content.md").read_bytes()
    assert manifest["bytes_utf8"] == len(content_bytes)
    content_txt = content_bytes.decode("utf-8")
    assert "$" not in content_txt
    assert "***" not in content_txt
    assert "dân số" not in content_txt.lower()
    assert content_txt.endswith("\n") and not content_txt.endswith("\n\n")
