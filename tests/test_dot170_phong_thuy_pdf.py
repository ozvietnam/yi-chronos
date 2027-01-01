"""Kiểm thử khóa hồi quy Đợt 170: ấn bản PDF `phong-thuy-thuc-chung-tong-hop-v1.0.pdf`."""
from __future__ import annotations

import json
import re
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "data/published/phong-thuy-thuc-chung-tong-hop-v1.0.pdf"
BOOK_DIR = ROOT / "data/restored_books/phong-thuy-thuc-chung-tong-hop"


def test_phong_thuy_pdf_and_manifest_clean():
    assert PDF.is_file()
    raw = PDF.read_bytes()
    assert raw[:5] == b"%PDF-"
    assert len(raw) > 250_000

    doc = fitz.open(str(PDF))
    assert len(doc) == 7
    toc = doc.get_toc()
    assert len(toc) >= 20

    full = "\n".join(p.get_text() for p in doc)
    assert len(re.findall(r"\*[^*\s]", full)) == 0
    leaks = re.findall(
        r"\.py\b|\.json\b|ADR-\d+|Iron Rule|sqlite3|Anh Thắng|LỖI P0|pytest|EXIT=|engine/|data/|core/|api/|client/|scripts/|tests/",
        full,
        re.I,
    )
    assert leaks == [], leaks
    bad_chars = [
        ch for ch in full if ord(ch) in (0xFFFD, 0x25CC) or 0x0B00 <= ord(ch) <= 0x0B7F
    ]
    assert bad_chars == []

    for marker in (
        "Chương 1 — Giải Phẫu Toán Học, Vật Lý Kiến Trúc, Dương Trạch & Trạch Nhật 2026",
        "Chương 2 — Giải Phẫu Đại Tam Nguyên 180 Năm Phi Tinh & Nhị Ngũ Giao Gia",
        "Chương 3 — Vật Lý Kiến Trúc 5 Đô Thị Việt Nam, La Bàn 24 Sơn & Lệch Pha Bát Trạch",
        "2.160",
        "55,56%",
        "44,10",
        "45,62",
        "36.000",
    ):
        assert marker in full, marker

    for stale in (
        "TIER_A",
        "TIER_C",
        "W-STRATA",
        "strata12_ratchet",
        "image_schema",
        "source_quote_zh",
        "source_rule_id",
        "source_wave",
        "primary_source_url",
        "D_4",
        "Z_2",
        "rule-tsuh-09",
        "rule-lh-02",
        "rule-dich-01",
        "rule-km-01",
        "rule-cd-01",
        "PUBLIC-DOMAIN",
        "packs=9",
        "Đợt 164",
        "Chăm Dưỡng",
    ):
        assert stale not in full, stale
    assert "4 quy luật Lục Hào, Mai Hoa Dịch Số, Kỳ Môn và Chu Dịch" in full

    manifest = json.loads((BOOK_DIR / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["published_pdf"] == "data/published/phong-thuy-thuc-chung-tong-hop-v1.0.pdf"
    content_bytes = (BOOK_DIR / "content.md").read_bytes()
    assert manifest["bytes_utf8"] == len(content_bytes)
    content_txt = content_bytes.decode("utf-8")
    assert "$" not in content_txt
    assert "***" not in content_txt
    assert content_txt.endswith("\n") and not content_txt.endswith("\n\n")
