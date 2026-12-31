# -*- coding: utf-8 -*-
"""Khóa chất lượng PDF song ngữ `Lục Nhâm Chỉ Nam & Đại Toàn — Cửu Tông Môn Cốt Yếu` (Đợt 200)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import fitz

_ROOT = Path(__file__).resolve().parents[2]
_BOOK_ID = "ky-mon-dai-luc-nham-chi-nam-pd"
_PDF_PATH = _ROOT / "data/published/luc-nham-chi-nam-dai-toan-v1.0.pdf"
_MD_PATH = _ROOT / "data/restored_books" / _BOOK_ID / "content.md"
_MANIFEST_PATH = _ROOT / "data/restored_books" / _BOOK_ID / "manifest.json"
_BAD_CPS = (0x0B09, 0x0A71, 0x07A1, 0x082F, 0x25CC, 0xFFFD, 0xFE0E, 0xFE0F)


def test_luc_nham_chi_nam_pdf_clean_full_width_and_ext_cjk() -> None:
    manifest = json.loads(_MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["published_pdf"] == "data/published/luc-nham-chi-nam-dai-toan-v1.0.pdf"
    assert _PDF_PATH.is_file()
    assert _PDF_PATH.read_bytes()[:5] == b"%PDF-"

    md_txt = _MD_PATH.read_text(encoding="utf-8")
    doc = fitz.open(_PDF_PATH)
    assert 18 <= len(doc) <= 30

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
    # Bảo toàn 5/5 ký tự CJK mở rộng Ext-A/B từ nguồn
    ext_src = sorted(set(ch for ch in md_txt if (0x3400 <= ord(ch) <= 0x4DBF) or (ord(ch) >= 0x20000)))
    assert len(ext_src) >= 5, f"Kỳ vọng >=5 ký tự CJK mở rộng, nhận {len(ext_src)}"
    for ch in ext_src:
        assert ch in full_txt, f"Thiếu ký tự CJK mở rộng U+{ord(ch):04X}"

    # Kiểm độ rộng trình bày tất cả trang nội dung (trang 3..N)
    for idx in range(2, len(doc)):
        blocks = doc[idx].get_text("blocks")
        span_w = max(b[2] for b in blocks) - min(b[0] for b in blocks)
        assert span_w >= 500.0, f"Trang {idx + 1} khổ nội dung bị hẹp: {span_w:.1f} pt"

    # Không rò thuật ngữ nội bộ / markdown thô / dấu == wiki
    for pat in (r"\bADR-\d+", r"founder", r"iron[\s_]rule", r"/Users/", r"\.py\b|\.vue\b|\.json\b", r"`", r"<!--", r"\*\*", r"=="):
        assert not re.search(pat, full_txt, re.I), f"Rò mẫu {pat}"
    # Khóa chống dẹt danh sách `**Điểm cốt lõi:**` -> `- ...`
    assert "Điểm cốt lõi: -" not in full_txt, "Danh sách Điểm cốt lõi bị dẹt thành đoạn văn"
    # Khóa vá lỗi #754: nhãn trích đoạn 20/36, Ngũ Hợp chuẩn & sạch từ sót tiếng Anh/dịch máy
    assert "20/36" in full_txt, "Thiếu nhãn trích đoạn 20/36 trên PDF"
    assert "Giáp–Kỷ" in full_txt and "Ất–Canh" in full_txt and "Mậu–Quý" in full_txt, "Thiếu bảng Ngũ Hợp chuẩn"
    for bad in (
        "Palm", "Tháng Will", "Thần Will", "thần Will", "Nhị Fan", "Chính Fan",
        "Thiên Fan", "Địa Fan", "Dan She", "Cấp Khom", "Lục Nhị", "Đại Lục Nhân",
        "Trung Chính (Giáp Ất)", "Giáp - Ất là hợp trung chính",
        "Bính - Đinh là hợp nhân nghĩa", "Mậu - Kỷ là hợp uy quyền",
        "Canh - Tân là hợp dâm dật", "Nhâm - Quý là hợp vô tình",
        "Kỷ - Dậu - Sửu hợp về Kim", "Teng Xa", "Teng Đằng Xà", "tháng sẽ",
        "file://",
    ):
        assert bad not in full_txt, f"Còn sót lỗi dịch máy {bad!r} trong PDF"
    assert "Tỵ–Dậu–Sửu" in full_txt, "Thiếu sửa Tam Hợp Kim Tỵ–Dậu–Sửu"
    assert b"beginbfchar\nendbfchar" not in _PDF_PATH.read_bytes(), "PDF chứa /ToUnicode <> rỗng"
