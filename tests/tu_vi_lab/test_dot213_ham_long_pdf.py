# -*- coding: utf-8 -*-
"""Khóa chất lượng PDF `Hám Long Kinh Toàn Tập — Dương Quân Tùng` (Đợt 213)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import fitz

_ROOT = Path(__file__).resolve().parents[2]
_BOOK_ID = "phong-thuy-ham-long-kinh-duong-quan-tung-pd"
_PDF_PATH = _ROOT / "data/published/ham-long-kinh-duong-quan-tung-v1.0.pdf"
_MANIFEST_PATH = _ROOT / "data/restored_books" / _BOOK_ID / "manifest.json"
_BAD_CPS = (0x0B09, 0x0A71, 0x07A1, 0x082F, 0x25CC, 0xFFFD, 0xFE0E, 0xFE0F)


def test_ham_long_kinh_pdf_clean_full_width() -> None:
    manifest = json.loads(_MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["published_pdf"] == "data/published/ham-long-kinh-duong-quan-tung-v1.0.pdf"
    assert _PDF_PATH.is_file()
    assert _PDF_PATH.read_bytes()[:5] == b"%PDF-"

    doc = fitz.open(_PDF_PATH)
    assert 6 <= len(doc) <= 18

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
        if i >= 3:
            blocks = page.get_text("blocks")
            span_w = max(b[2] for b in blocks) - min(b[0] for b in blocks)
            assert span_w >= 500.0, f"Trang {i} khổ nội dung bị hẹp: {span_w:.1f} pt"
        for b in page.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                for sp in ln.get("spans", []):
                    assert "LastResort" not in sp["font"], f"Trang {i} dùng LastResort: {sp['text'][:20]}"
                    assert "Times" not in sp["font"], f"Trang {i} dùng Times: {sp['font']}"
        for cp in _BAD_CPS:
            assert chr(cp) not in txt, f"Trang {i} chứa ký tự lỗi U+{cp:04X}"

    full_txt = "\n".join(all_text_parts)
    for pat in (r"\bADR-\d+", r"founder", r"iron[\s_]rule", r"/Users/", r"\.py\b|\.vue\b|\.json\b", r"`", r"<!--", r"\*", r"==", r":\s*-\s+", r"<->"):
        assert not re.search(pat, full_txt, re.I), f"Rò mẫu {pat}"
    # Khóa hồi quy #796: _clean_md() phải chèn dòng trống trước danh sách đánh số, không gộp 1. ... 2. cùng dòng
    assert not re.search(r"\b1\.[ \t]+[^\n]*\b2\.[ \t]+", full_txt), "Danh sách đánh số bị gộp chung 1 đoạn văn"
    assert len(re.findall(r"^\s*\d+\.[ \t]*$", full_txt, re.M)) >= 25, "Thiếu marker danh sách đánh số tách dòng (bị gộp đoạn)"
