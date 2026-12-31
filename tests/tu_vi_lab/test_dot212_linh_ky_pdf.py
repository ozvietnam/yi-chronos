# -*- coding: utf-8 -*-
"""Khóa chất lượng PDF `Linh Kỳ Kinh Toàn Tập — Đủ 125 Quẻ` (Đợt 212)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import fitz

_ROOT = Path(__file__).resolve().parents[2]
_BOOK_ID = "mai-hoa-linh-ky-kinh-toan-tap-pd"
_PDF_PATH = _ROOT / "data/published/linh-ky-kinh-125-que-v1.0.pdf"
_MANIFEST_PATH = _ROOT / "data/restored_books" / _BOOK_ID / "manifest.json"
_BAD_CPS = (0x0B09, 0x0A71, 0x07A1, 0x082F, 0x25CC, 0xFFFD, 0xFE0E, 0xFE0F)


def test_linh_ky_kinh_pdf_clean_full_width_and_125_hexagrams() -> None:
    manifest = json.loads(_MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["published_pdf"] == "data/published/linh-ky-kinh-125-que-v1.0.pdf"
    assert _PDF_PATH.is_file()
    assert _PDF_PATH.read_bytes()[:5] == b"%PDF-"

    doc = fitz.open(_PDF_PATH)
    assert 8 <= len(doc) <= 20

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
    # Bảo toàn trọn 125/125 quẻ (001..125)
    for num in range(1, 126):
        assert re.search(rf"\b{num:03d}\s*·", full_txt), f"Thiếu quẻ {num:03d}"

    for pat in (r"\bADR-\d+", r"founder", r"iron[\s_]rule", r"/Users/", r"\.py\b|\.vue\b|\.json\b", r"`", r"<!--", r"\*", r"==", r":\s*-\s+", r"<->", r"file://"):
        assert not re.search(pat, full_txt, re.I), f"Rò mẫu {pat}"
    # Khóa chống WeasyPrint bỏ qua <ol start="N"> lặp "1. 017 ·" ... "1. 113 ·"
    # (fitz tách marker thành dòng riêng "1.", nên phải kiểm cả dòng marker độc lập lẫn ghép dòng)
    assert not re.search(r"^\s*\d+\.\s*$", full_txt, re.M), "PDF còn dòng đánh số <ol> độc lập (ví dụ '1.')"
    assert not re.search(r"(?:^|\n)\s*1\.\s+0\d\d\s*·|(?:^|\n)\s*1\.\s+1\d\d\s*·", full_txt), "Lặp đánh số 1. trước mã quẻ"
    assert not any("Menlo" in str(f[3]) for pg in doc for f in pg.get_fonts()), "PDF dùng Menlo"
    # Giải nén từng stream /ToUnicode thật (không quét byte nén FlateDecode)
    tounicode_xrefs = {
        int(m.group(1))
        for pg in doc
        for f in pg.get_fonts()
        for m in [re.search(r"/ToUnicode\s+(\d+)\s+0\s+R", doc.xref_object(f[0]))]
        if m
    }
    assert tounicode_xrefs, "PDF thiếu bảng /ToUnicode"
    for xref in sorted(tounicode_xrefs):
        stream = doc.xref_stream(xref) or b""
        assert stream, f"/ToUnicode xref {xref} rỗng"
        assert b"beginbfchar\nendbfchar" not in stream, f"/ToUnicode xref {xref} chứa cặp bfchar rỗng"
        assert not re.search(rb"\b0\s+beginbfchar\b", stream), f"/ToUnicode xref {xref} có 0 bfchar"
