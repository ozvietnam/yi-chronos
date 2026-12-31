from __future__ import annotations

import json
import re
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]
BOOK_ID = "lich-hiep-ky-bien-phuong-thu-tinh-hoa-pd"
REL_PDF = "data/published/hiep-ky-bien-phuong-ban-nguyen-v1.0.pdf"


def test_dot234_hiep_ky_ban_nguyen_pdf_quality() -> None:
    manifest = json.loads((ROOT / "data/restored_books" / BOOK_ID / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["published_pdf"] == REL_PDF

    pdf_path = ROOT / REL_PDF
    assert pdf_path.is_file()
    assert pdf_path.stat().st_size > 400_000

    doc = fitz.open(pdf_path)
    assert len(doc) == 19
    full_text_parts: list[str] = []
    fonts_used: set[str] = set()
    for idx, page in enumerate(doc, 1):
        assert 590 <= page.rect.width <= 600
        assert 838 <= page.rect.height <= 846
        text = page.get_text("text")
        full_text_parts.append(text)
        for f in page.get_fonts():
            fonts_used.add(f[3])
        if idx == 2:
            assert len(text.strip()) >= 800, f"Mục lục p2 quá ngắn: {len(text.strip())}"
        if idx >= 3:
            max_blk_w = max(
                (b[2] - b[0] for b in page.get_text("blocks") if b[6] == 0 and b[4].strip()),
                default=0.0,
            )
            assert max_blk_w >= 500.0, f"Trang {idx} bị bó hẹp: {max_blk_w}"
            assert len(text.strip()) >= 4000, f"Trang {idx} quá thưa: {len(text.strip())}"

        for bl in page.get_text("rawdict")["blocks"]:
            for ln in bl.get("lines", []):
                chars = [
                    (c["c"], c["bbox"][0], c["bbox"][2], "Bold" in sp["font"])
                    for sp in ln["spans"]
                    for c in sp.get("chars", [])
                ]
                for left, right in zip(chars, chars[1:]):
                    if (
                        left[3]
                        and not right[3]
                        and left[0] != " "
                        and right[0] != " "
                        and right[0] not in ",.;:!?)→↔"
                    ):
                        assert right[1] - left[2] >= 1.0, f"Trang {idx} dính chữ sau in đậm: {left[0]!r}{right[0]!r}"

    full_text = "\n".join(full_text_parts)
    assert not any("LastResort" in fn or "Times" in fn for fn in fonts_used)
    for forbidden in (
        r"\*",
        r":\s*-\s+",
        r"<->",
        r" -> ",
        r"==",
        r"<!--",
        r"`",
        r"founder|engine/|iron.?rule|192\.168\.|/Users/|campbell|1931",
        r"\ufffd",
    ):
        assert not re.search(forbidden, full_text, flags=re.I), f"Còn vết {forbidden} trong PDF"

    for heading in (
        "Khâm Định Hiệp Kỷ Biện Phương Thư",
        "Bản Nguyên",
        "Lục Giáp",
        "Nhị Thập Tứ Sơn",
        "Đại Du Niên",
    ):
        assert heading in full_text
