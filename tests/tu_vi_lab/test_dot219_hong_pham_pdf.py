from __future__ import annotations

import json
import re
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]
BOOK_ID = "ha-lac-thai-tram-hong-pham-hoang-cuc-pd"
REL_PDF = "data/published/hong-pham-hoang-cuc-noi-thien-v1.0.pdf"

_CJK_RE = re.compile(
    r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af\ue000-\uf8ff\U00020000-\U0003134a\U0001d300-\U0001d35f]"
)


def test_dot219_hong_pham_hoang_cuc_pdf_quality() -> None:
    manifest = json.loads((ROOT / "data/restored_books" / BOOK_ID / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["published_pdf"] == REL_PDF

    pdf_path = ROOT / REL_PDF
    assert pdf_path.is_file()
    assert pdf_path.stat().st_size > 80_000

    doc = fitz.open(pdf_path)
    assert len(doc) == 10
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
            min_chars = 1800 if idx == len(doc) else 3000
            assert len(text.strip()) >= min_chars, f"Trang {idx} quá thưa: {len(text.strip())} < {min_chars}"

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
                        and "→" not in right["text"][0]
                    ):
                        assert right["bbox"][0] - left["bbox"][2] >= 1.5, (
                            f"Trang {idx} dính chữ sau in đậm: {left['text']!r} | {right['text']!r}"
                        )

    full_text = "\n".join(full_text_parts)
    assert not any(bad_fn in fn for fn in fonts_used for bad_fn in ("LastResort", "Times", "Menlo"))
    assert not _CJK_RE.search(full_text), "Không để chữ Hán trên bản PDF thuần Việt (test_w18)"
    for forbidden in (r"\*", r":\s*-\s+", r"<->", r" -> ", r"==", r"<!--", r"`", r"founder|engine/|iron.?rule|192\.168\.", r"\ufffd"):
        assert not re.search(forbidden, full_text, flags=re.I), f"Còn vết {forbidden} trong PDF"

    for heading in (
        "Hồng Phạm Hoàng Cực Nội Thiên",
        "Nội Thiên Thượng",
        "Nội Thiên Trung",
        "Nội Thiên Hạ",
        "81 Số",
        "Ma Trận 9×9×81 = 6.561",
        "Từ Điển Cổ Thư 4 Cột",
    ):
        assert heading in full_text

    # Xác nhận sửa lỗi WeasyPrint bỏ qua <ol start='2'> / <ol start='3'> tại p5, p8, p9.
    p5 = doc[4].get_text("text")
    p8 = doc[7].get_text("text")
    p9 = doc[8].get_text("text")
    assert p5.count("2. ") >= 1 and p5.count("3. ") >= 1, "Trang 5 thiếu đánh số 2./3. cho <ol start>"
    assert p8.count("2. ") >= 1 and p8.count("3. ") >= 1, "Trang 8 thiếu đánh số 2./3. cho <ol start>"
    assert p9.count("2. ") >= 1 and p9.count("3. ") >= 1, "Trang 9 thiếu đánh số 2./3. cho <ol start>"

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
            if "<>" in ln or "<01f7> <01d4>" in ln.lower():
                broken_tounicode.append(f"xref {xref}: {ln.strip()}")
    assert not broken_tounicode, f"Lỗi bảng /ToUnicode sau giải nén: {broken_tounicode}"

    # Xác nhận 4 chuỗi Pinyin mang dấu hỏi ngược (caron) giữ nguyên văn khi copy/trích xuất.
    for pinyin in (
        "Hóngfàn Jiǔchóu",
        "Xiàng yǐ ǒu · Shù yǐ jī",
        "Lǐshù · Qìshù · Xíngshù",
        "Xiǎochéng Bāshíyī · Dàchéng",
    ):
        assert pinyin in full_text, f"Pinyin trong PDF bị vỡ: thiếu {pinyin!r}"
