from __future__ import annotations

import json
import re
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]
BOOK_ID = "phong-thuy-thoi-quan-thien-phat-vi-luan-pd"
REL_PDF = "data/published/phong-thuy-thoi-quan-thien-v1.0.pdf"
_CJK_RE = re.compile(
    r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af\ue000-\uf8ff\U00020000-\U0003134a\U0001d300-\U0001d35f]"
)


def test_dot249_thoi_quan_thien_pdf_quality() -> None:
    manifest = json.loads((ROOT / "data/restored_books" / BOOK_ID / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["published_pdf"] == REL_PDF

    pdf_path = ROOT / REL_PDF
    assert pdf_path.is_file()
    assert pdf_path.stat().st_size > 80_000

    doc = fitz.open(pdf_path)
    assert 10 <= len(doc) <= 14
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
            max_blk_w = max(
                (b[2] - b[0] for b in page.get_text("blocks") if b[6] == 0 and b[4].strip()),
                default=0.0,
            )
            assert max_blk_w >= 500.0, f"Trang {idx} bị bó hẹp: {max_blk_w}"
            assert len(text.strip()) >= 1400, f"Trang {idx} quá thưa: {len(text.strip())}"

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
                        and right[0] not in ",.;:!?)→↔—–"
                    ):
                        assert right[1] - left[2] >= 1.0, f"Trang {idx} dính chữ sau in đậm: {left[0]!r}{right[0]!r}"

    full_text = "\n".join(full_text_parts)
    assert not any("LastResort" in fn or "Times" in fn or "PingFang" in fn for fn in fonts_used)
    assert not _CJK_RE.search(full_text), "Không để chữ Hán trên bản PDF thuần Việt"
    for forbidden in (
        r"#",
        r":[A-Za-zÀ-ỹ]",
        r"\)[A-Za-zÀ-ỹ]",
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

    broken_tounicode: list[str] = []
    for xref in range(1, doc.xref_length()):
        try:
            raw_stream = doc.xref_stream(xref)
        except Exception:
            continue
        if not raw_stream or (b"beginbfchar" not in raw_stream and b"beginbfrange" not in raw_stream):
            continue
        for ln in raw_stream.decode("latin1", errors="replace").splitlines():
            if "<>" in ln or "<01f7> <01d4>" in ln.lower() or "<01f7> <01d0>" in ln.lower():
                broken_tounicode.append(f"xref {xref}: {ln.strip()}")
    assert not broken_tounicode, f"Lỗi bảng /ToUnicode sau giải nén: {broken_tounicode}"

    for heading in (
        "Thôi Quan Thiên",
        "Phát Vi Luận",
        "Bình Long Thiên",
        "Bình Huyệt Thiên",
        "Bình Sa Thiên",
        "Bình Thủy Thiên",
    ):
        assert heading in full_text
