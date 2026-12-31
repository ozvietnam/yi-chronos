# -*- coding: utf-8 -*-
"""Khóa chất lượng PDF `Tiềm Hư & Tiềm Hư Phát Vi Luận` (Đợt 206)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import fitz

_ROOT = Path(__file__).resolve().parents[2]
_BOOK_ID = "ha-lac-tu-ma-quang-tiem-hu-luan-pd"
_PDF_PATH = _ROOT / "data/published/tiem-hu-phat-vi-luan-v1.0.pdf"
_MANIFEST_PATH = _ROOT / "data/restored_books" / _BOOK_ID / "manifest.json"
_BAD_CPS = (0x0B09, 0x0A71, 0x07A1, 0x082F, 0x25CC, 0xFFFD, 0xFE0E, 0xFE0F)
_CJK_RE = re.compile(
    r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af\ue000-\uf8ff\U00020000-\U0003134a\U0001d300-\U0001d35f]"
)


def test_tiem_hu_luan_pdf_clean_full_width() -> None:
    manifest = json.loads(_MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["published_pdf"] == "data/published/tiem-hu-phat-vi-luan-v1.0.pdf"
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
                    assert "PingFang" not in sp["font"], f"Trang {i} dùng PingFang: {sp['font']}"
        for cp in _BAD_CPS:
            assert chr(cp) not in txt, f"Trang {i} chứa ký tự lỗi U+{cp:04X}"

    full_txt = "\n".join(all_text_parts)
    assert not _CJK_RE.search(full_txt), "Không để chữ Hán trên bản PDF thuần Việt (test_w16)"
    for pat in (r"\bADR-\d+", r"founder", r"iron[\s_]rule", r"/Users/", r"\.py\b|\.vue\b|\.json\b", r"`", r"<!--", r"\*\*", r"==", r":\s*-\s+"):
        assert not re.search(pat, full_txt, re.I), f"Rò mẫu {pat}"

    # Xác nhận giải nén toàn bộ stream /ToUnicode: không còn mapping rỗng <> hay vỡ glyph Pinyin.
    broken_tounicode: list[str] = []
    for xref in range(1, doc.xref_length()):
        try:
            raw_stream = doc.xref_stream(xref)
        except Exception:
            continue
        if not raw_stream or b"beginbfchar" not in raw_stream:
            continue
        for ln in raw_stream.decode("latin1", errors="replace").splitlines():
            if "<>" in ln or "<01f7> <01d4>" in ln.lower() or "<01f7> <01d0>" in ln.lower():
                broken_tounicode.append(f"xref {xref}: {ln.strip()}")
    assert not broken_tounicode, f"Lỗi bảng /ToUnicode sau giải nén: {broken_tounicode}"

    for pinyin in ("Fǔ", "Wǔshíwǔ", "Xiǎn", "Yǎng", "wǔ", "zhǔ"):
        assert pinyin in full_txt, f"Pinyin trong PDF bị vỡ: thiếu {pinyin!r}"
