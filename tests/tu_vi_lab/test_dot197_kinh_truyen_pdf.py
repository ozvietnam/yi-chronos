# -*- coding: utf-8 -*-
"""Khóa chất lượng PDF song ngữ `Kinh Truyện Thích Từ — Trọn 10 Quyển & 160 Hư Từ Cổ Văn` (Đợt 197)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import fitz

_ROOT = Path(__file__).resolve().parents[2]
_BOOK_ID = "kinh-dich-kinh-truyen-thich-tu-160-hu-tu"
_PDF_PATH = _ROOT / "data/published/kinh-dich-kinh-truyen-thich-tu-v1.0.pdf"
_MD_PATH = _ROOT / "data/restored_books" / _BOOK_ID / "content.md"
_MANIFEST_PATH = _ROOT / "data/restored_books" / _BOOK_ID / "manifest.json"
_BAD_CPS = (0x0B09, 0x0A71, 0x07A1, 0x082F, 0x25CC, 0xFFFD, 0xFE0E, 0xFE0F)


def test_kinh_truyen_pdf_clean_full_width_and_complete() -> None:
    manifest = json.loads(_MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["published_pdf"] == "data/published/kinh-dich-kinh-truyen-thich-tu-v1.0.pdf"
    assert _PDF_PATH.is_file()
    assert _PDF_PATH.read_bytes()[:5] == b"%PDF-"

    md_txt = _MD_PATH.read_text(encoding="utf-8")
    doc = fitz.open(_PDF_PATH)
    assert 20 <= len(doc) <= 40

    all_text_parts: list[str] = []
    for i, page in enumerate(doc, 1):
        w_cm = page.rect.width * 2.54 / 72
        h_cm = page.rect.height * 2.54 / 72
        assert 20.8 <= w_cm <= 21.2
        assert 29.5 <= h_cm <= 29.9
        txt = page.get_text("text")
        all_text_parts.append(txt)
        if i > 1:
            assert len(txt.strip()) >= 300, f"Trang {i} quá ngắn: {len(txt.strip())} ký tự"
        for b in page.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                for sp in ln.get("spans", []):
                    assert "LastResort" not in sp["font"], f"Trang {i} dùng LastResort: {sp['text'][:20]}"
                    assert "Times" not in sp["font"], f"Trang {i} dùng Times: {sp['font']}"
        for cp in _BAD_CPS:
            assert chr(cp) not in txt, f"Trang {i} chứa ký tự lỗi U+{cp:04X}"

    full_txt = "\n".join(all_text_parts)
    # Bảo toàn trọn 160 mục hư từ cổ văn (#1..#160)
    for num in range(1, 161):
        assert re.search(rf"#{num}\s*·", full_txt), f"Thiếu mục hư từ #{num}"

    # Bảo toàn ký tự CJK mở rộng (Ext-A/B/C) từ nguồn
    ext_src = sorted(set(ch for ch in md_txt if (0x3400 <= ord(ch) <= 0x4DBF) or (ord(ch) >= 0x20000)))
    assert ext_src, "Nguồn phải có ít nhất 1 ký tự CJK mở rộng"
    for ch in ext_src:
        assert ch in full_txt, f"Thiếu ký tự CJK mở rộng U+{ord(ch):04X}"

    # Kiểm độ rộng trình bày trang nội dung đầu (trang 3)
    blocks = doc[2].get_text("blocks")
    span_w = max(b[2] for b in blocks) - min(b[0] for b in blocks)
    assert span_w >= 500.0, f"Khổ nội dung bị hẹp: {span_w:.1f} pt"

    # Không rò thuật ngữ nội bộ / markdown thô
    for pat in (r"\bADR-\d+", r"founder", r"iron[\s_]rule", r"/Users/", r"\.py\b|\.vue\b|\.json\b", r"`", r"<!--", r"\*\*"):
        assert not re.search(pat, full_txt, re.I), f"Rò mẫu {pat}"
