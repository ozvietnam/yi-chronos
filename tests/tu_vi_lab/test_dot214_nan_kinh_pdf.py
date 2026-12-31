# -*- coding: utf-8 -*-
"""Khóa chất lượng PDF `Hoàng Đế Bát Thập Nhất Nạn Kinh — Trọn 81 Nạn` (Đợt 214)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import fitz

_ROOT = Path(__file__).resolve().parents[2]
_BOOK_ID = "kinh-dich-bat-thap-nhat-nan-kinh-pd"
_PDF_PATH = _ROOT / "data/published/hoang-de-81-nan-kinh-v1.0.pdf"
_MANIFEST_PATH = _ROOT / "data/restored_books" / _BOOK_ID / "manifest.json"
_BAD_CPS = (0x0B09, 0x0A71, 0x07A1, 0x082F, 0x25CC, 0xFFFD, 0xFE0E, 0xFE0F)


def test_nan_kinh_81_pdf_clean_full_width() -> None:
    manifest = json.loads(_MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["published_pdf"] == "data/published/hoang-de-81-nan-kinh-v1.0.pdf"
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
    # Khóa hồi quy #797: bìa tr.1 không được chứa chữ Hán (khớp test_w14_pd_nankinh_kymon.py:131)
    assert not re.search(r"[\u4e00-\u9fff]", all_text_parts[0]), "Bìa trang 1 còn chữ Hán làm đỏ test_w14"
    # Khóa chống WeasyPrint 68.1 reset <ol start="N"> về 1. ở các mục nối tiếp
    # (fitz tách marker thành dòng riêng, nên kiểm thẳng chuỗi marker độc lập khớp 7 nhóm <ol> / 25 mục)
    expected_markers = [
        "1", "2", "3",
        "1", "2", "3",
        "1", "2", "3", "4",
        "1", "2", "3", "4", "5",
        "1", "2", "3", "4",
        "1", "2", "3",
        "1", "2", "3",
    ]
    actual_markers = re.findall(r"^\s*(\d+)\.\s*$", full_txt, re.M)
    assert actual_markers == expected_markers, f"Chuỗi đánh số <ol> lệch: {actual_markers}"
