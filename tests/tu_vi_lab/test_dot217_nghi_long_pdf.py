from __future__ import annotations

import json
import re
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]
BOOK_ID = "phong-thuy-nghi-long-kinh-thap-van-pd"
REL_PDF = "data/published/nghi-long-kinh-thap-van-v1.0.pdf"


def test_dot217_nghi_long_kinh_pdf_quality() -> None:
    manifest = json.loads((ROOT / "data/restored_books" / BOOK_ID / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["published_pdf"] == REL_PDF

    pdf_path = ROOT / REL_PDF
    assert pdf_path.is_file()
    assert pdf_path.stat().st_size > 120_000

    doc = fitz.open(pdf_path)
    assert len(doc) == 6
    full_text_parts: list[str] = []
    fonts_used: set[str] = set()
    for idx, page in enumerate(doc, 1):
        assert 590 <= page.rect.width <= 600
        assert 838 <= page.rect.height <= 846
        text = page.get_text("text")
        full_text_parts.append(text)
        for f in page.get_fonts():
            fonts_used.add(f[3])
        if idx >= 3:
            max_w = max(
                (b[2] - b[0] for b in page.get_text("blocks") if b[6] == 0 and b[4].strip()),
                default=0.0,
            )
            assert max_w >= 500.0, f"Trang {idx} bị bó hẹp: {max_w}"
            assert len(text.strip()) >= 4000, f"Trang {idx} quá thưa: {len(text.strip())}"

        for bl in page.get_text("dict")["blocks"]:
            for ln in bl.get("lines", []):
                spans = ln["spans"]
                for left, right in zip(spans, spans[1:]):
                    if (
                        "Bold" in left["font"]
                        and "Bold" not in right["font"]
                        and not left["text"].endswith(" ")
                        and right["text"]
                        and not right["text"][0].isspace()
                        and right["text"][0] not in ",.;:!?)"
                    ):
                        assert right["bbox"][0] - left["bbox"][2] >= 1.5, (
                            f"Trang {idx} dính chữ sau in đậm: {left['text']!r} | {right['text']!r}"
                        )

    full_text = "\n".join(full_text_parts)
    assert not any("LastResort" in fn or "Times" in fn for fn in fonts_used)
    for forbidden in (r"\*", r":\s*-\s+", r"<->", r" -> ", r"==", r"<!--", r"`", r"founder|engine/|iron.?rule|192\.168\."):
        assert not re.search(forbidden, full_text, flags=re.I), f"Còn vết {forbidden} trong PDF"

    for heading in (
        "Nghi Long Kinh · Thượng Thiên",
        "Nghi Long Kinh · Trung Thiên",
        "Nghi Long Kinh · Hạ Thiên",
        "Nghi Long Thập Vấn",
        "10. Hỏi về Nhịp Bác Hoán Đủ 9 Tới 12 Đốt",
    ):
        assert heading in full_text
    assert "Tham → Cự → Lộc → Văn → Liêm → Vũ → Phá → Phụ → Bật" in full_text
    assert not re.search(r"sạt:\s*1\.\s+Huyệt", full_text), "Danh sách 1..5 bị dồn dòng"
    for item in ("Huyệt Nhũ Đầu:", "Huyệt Thoa Kiềm:", "Huyệt Ngưỡng Chưởng", "Huyệt Oa Khoa:", "Huyệt Tiêm Thương"):
        assert f"\n{item}" in full_text or item in full_text

